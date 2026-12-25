# RandomLiveSet - Remote Script (Gegenstueck zum M4L-Device RandomLiveSet.amxd)
# Empfaengt OSC auf 127.0.0.1:9761, meldet den Status an 127.0.0.1:9762.
from __future__ import absolute_import
import fnmatch
import io
import os
import random
import re
import socket
import struct
import subprocess
import sys
import traceback

from . import presets

from _Framework.ControlSurface import ControlSurface

from . import plugindb

RX = ("127.0.0.1", 9761)
TX = ("127.0.0.1", 9762)
SLOTS = 10

# Reihenfolge muss zum Menue im M4L-Device passen.
# Pro Art: akzeptierte Ordnernamen unter "Sounds" (ohne Gross-/Kleinschreibung).
CATEGORIES = [
    ("Drums", []),
    ("Drums (Empty)", []),
    ("Bass", ["bass"]),
    ("Brass", ["brass"]),
    ("Guitar & Plucked", ["guitar & plucked"]),
    ("Lead", ["lead", "synth lead"]),
    ("Mallets", ["mallets"]),
    ("Pad", ["pad"]),
    ("Piano & Keys", ["piano & keys"]),
    ("Strings", ["strings"]),
    ("Voice", ["voice", "voices"]),
    ("Woodwind", ["woodwind", "winds"]),
    ("Ambience & FX", ["ambience & fx", "ambient & evolving", "effects"]),
    ("All", []),
    ("VST: Keys", []),
    ("VST: Analog", []),
    ("VST: Wavetable", []),
    ("VST: FM-Digital", []),
    ("VST: Sampler", []),
    ("VST: Hybrid", []),
    ("VST: Acoustic", []),
    ("VST: Experimentell", []),
    ("VST: All (List)", []),
    ("VST: All Installed", []),
    ("External: All (List)", []),
]
START_VOLUME_DB = -6.0  # Pegel neu erstellter Spuren (Drum Racks: 0 dB)
EMPTY = 1     # leeres Drum Rack
ALLE = 13
VST = 14      # ab hier VST-Kategorien, Reihenfolge wie SYNTHESE
VST_ALL = 22
VST_ANY = 23  # alle installierten Plugins
EXT = 24      # externe Instrumente aus external_instruments.txt
# Max-for-Live- und externe Instrumente: MPE nicht gesichert (Granulator III kann MPE)
NO_MPE_CLASSES = ("MxDeviceInstrument", "ProxyInstrumentDevice")
SYNTHESE = ['Keys', 'Analog', 'Wavetable', 'FM-Digital', 'Sampler', 'Hybrid', 'Acoustic Instruments', 'Experimentell']
HERE = os.path.dirname(os.path.abspath(__file__))
RANDOMIZE_FILE = os.path.join(HERE, "randomize_params.txt")
PLUGIN_FILE = os.path.join(HERE, "vst_plugins.txt")
PRESET_FILE = os.path.join(HERE, "presets.txt")
EXTERNAL_FILE = os.path.join(HERE, "external_instruments.txt")
WINDOW_FILE = os.path.join(HERE, "window.txt")  # Fensterposition und -groesse (global)
NO_INSTRUMENT_FILE = os.path.join(HERE, "non_instruments.txt")
PLUGIN_CLASSES = ("PluginDevice", "AuPluginDevice")
PRESET_ENDINGS = (".adg", ".adv")
PROTECTED = "ls-scalelights"  # Spuren mit diesem Namensteil werden nie ueberschrieben


def osc_string(text):
    data = text.encode("utf-8") + b"\0"
    return data + b"\0" * (-len(data) % 4)


def osc_message(address, *args):
    """OSC-Nachricht aus int- und Text-Argumenten."""
    tags = "".join("i" if isinstance(a, int) else "s" for a in args)
    body = b"".join(struct.pack(">i", a) if isinstance(a, int) else osc_string(a) for a in args)
    return osc_string(address) + osc_string("," + tags) + body


def osc_parse(data):
    """Liest Adresse und int/float-Argumente einer OSC-Nachricht."""
    def read_string(pos):
        end = data.index(b"\0", pos)
        return data[pos:end].decode("utf-8"), (end + 4) & ~3

    address, pos = read_string(0)
    args = []
    if pos < len(data):
        tags, pos = read_string(pos)
        for tag in tags[1:]:
            if tag in "if":
                value = struct.unpack(">" + tag, data[pos:pos + 4])[0]
                args.append(int(value))
                pos += 4
    return address, args


def is_protected(track):
    return PROTECTED in track.name.lower()


def plugin_key(name):
    name = name.strip().lower()
    for ending in (".vst3", ".vst", ".component", ".dll"):
        if name.endswith(ending):
            return name[:-len(ending)]
    return name


def ext_key(name):
    """Schluessel fuer externe Instrumente: Kleinschreibung ohne .adv/.adg."""
    name = re.sub(r"\s+", " ", name.strip().lower())
    for ending in PRESET_ENDINGS:
        if name.endswith(ending):
            return name[:-len(ending)]
    return name


# Sektionsschalter: ist der Schalter aus, werden seine Parameter nicht randomisiert.
def _osc_gates():
    return [("Osc-%s On" % x, ["osc-%s *" % x.lower(), "%se *" % x.lower()]) for x in "BCD"]


_SAMPLE_GATES = [("F On", ["filter *", "filt *"]), ("Fe On", ["fe *"]), ("Pe On", ["pe *"]),
                 ("L On", ["l *"]), ("L 1 On", ["l 1 *"]), ("L 2 On", ["l 2 *"]),
                 ("Shaper On", ["shaper *"])]
GATES = {
    "operator": _osc_gates() + [("Filter On", ["filter *", "fe *"]), ("LFO On", ["lfo *"]),
                                ("Pe On", ["pe *"])],
    "analog": [("F1 On/Off", ["f1 *", "feg1 *"]), ("F2 On/Off", ["f2 *", "feg2 *"]),
               ("OSC1 On/Off", ["osc1 *", "o1 *"]), ("OSC2 On/Off", ["osc2 *", "o2 *"]),
               ("LFO1 On/Off", ["lfo1 *"]), ("LFO2 On/Off", ["lfo2 *"]), ("Noise On/Off", ["noise *"])],
    "wavetable": [("Osc 1 On", ["osc 1 *"]), ("Osc 2 On", ["osc 2 *"]), ("Sub On", ["sub *"]),
                  ("Flt 1 On", ["flt 1 *"]), ("Flt 2 On", ["flt 2 *"])],
    "drift": [("Osc 1 On", ["osc 1 *"])],
    "meld": [("A On", ["a *"]), ("B On", ["b *"]), ("A Filter On", ["a filter *"]),
             ("B Filter On", ["b filter *"])],
    "collision": [("Mallet On/Off", ["mallet *"]), ("Noise On/Off", ["noise *"]),
                  ("Res 1 On/Off", ["res 1 *"]), ("Res 2 On/Off", ["res 2 *"])],
    "tension": [("Filter On/Off", ["filter *", "feg *"]), ("Body On/Off", ["body *"]),
                ("LFO On/Off", ["lfo *"]), ("Damper On", ["damper *", "d *"]),
                ("Term On/Off", ["term *"]), ("Exc On/Off", ["exc *"]),
                ("Pickup On/Off", ["pickup *"])],
    "sampler": _SAMPLE_GATES,
    "simpler": _SAMPLE_GATES,
}


class RandomLiveSet(ControlSurface):

    def __init__(self, c_instance):
        ControlSurface.__init__(self, c_instance)
        self._queue = []
        self._cache = {}
        self._report = []
        self._failed = set()  # Plugins, die in dieser Sitzung nicht geladen haben
        self._mpe = 0  # 0 beide, 1 nur MPE, 2 ohne MPE
        self._tracks = list(range(SLOTS))  # Spalte -> Spurindex
        self._count = 10  # sichtbare Spalten
        self._kinds = None  # Plugin -> Instrument ja/nein, aus Lives Datenbank
        self._details = {}  # Plugin -> Eintraege der Datenbank (Diagnose)
        self._folders = {}  # Plugin -> Browser-Ordner (Diagnose)
        self._amount = 25  # Staerke von "Randomize" in Prozent
        self._base = {}  # Parameter -> Ausgangswert vor dem ersten "Randomize"
        self._last = {}  # Parameter -> zuletzt gesetzter Wert
        self._logged = set()
        self._running = True
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sock.setblocking(False)
        try:
            self._sock.bind(RX)
        except OSError as error:
            self.log_message("RandomLiveSet: Port belegt: %s" % error)
        self.schedule_message(1, self._tick)

    def disconnect(self):
        self._running = False
        self._sock.close()
        ControlSurface.disconnect(self)

    # ---------- Kommunikation ----------

    def _status(self, text):
        self.log_message("RandomLiveSet: " + text)
        self.show_message(text)
        try:
            packet = osc_string("/rls/status") + osc_string(",s") + osc_string(text)
            self._sock.sendto(packet, TX)
        except OSError:
            pass

    def _save_window(self, left, top, percent):
        try:
            with io.open(WINDOW_FILE, "w", encoding="utf-8") as handle:
                handle.write(u"# Position and size of the floating window (written automatically, may be deleted)\n"
                             u"left = %d\ntop = %d\nscale = %d\n" % (left, top, percent))
        except IOError:
            self.log_message("RandomLiveSet: window.txt konnte nicht geschrieben werden")

    def _open_readme(self):
        path = os.path.join(HERE, "README.md")
        try:
            if not os.path.exists(path):
                self.show_message("RandomLiveSet: README.md not found in " + HERE)
                return
            if sys.platform.startswith("win"):
                os.startfile(path)  # noqa
            else:
                subprocess.Popen(["open", path])
        except Exception as error:
            self.log_message("RandomLiveSet: README konnte nicht geoeffnet werden: %s" % error)
            self.show_message("RandomLiveSet: could not open README.md")

    def _send_window(self):
        values = {}
        try:
            with io.open(WINDOW_FILE, encoding="utf-8") as handle:
                for line in handle:
                    key, _, value = line.split("#")[0].partition("=")
                    if value.strip():
                        values[key.strip()] = int(float(value))
            self._sock.sendto(osc_message("/rls/window_def", values["left"], values["top"], values["scale"]), TX)
        except (IOError, OSError, ValueError, KeyError):
            pass  # keine oder ungueltige Datei: Standardposition

    def _send_presets(self):
        """Schickt presets.txt an das Device (das Menue dort wird neu aufgebaut)."""
        try:
            self._sock.sendto(osc_message("/rls/presets_clear", 0), TX)
            for index, preset in enumerate(presets.load(PRESET_FILE, self.log_message)):
                cells = [number for cell in preset["cells"] for number in cell]
                self._sock.sendto(osc_message("/rls/preset_def", index, preset["tracks"], preset["amount"],
                                              preset["mpe"], *(cells + [preset["name"]])), TX)
        except OSError:
            pass

    def _tick(self):
        if not self._running:
            return
        try:
            if self._queue:
                action, slot, category = self._queue.pop(0)  # ein Slot pro Tick
                action(slot, category)
                if not self._queue:
                    self._status("Done. " + " | ".join(self._report) if self._report else "Done.")
            else:
                self._receive()
        except Exception as error:
            self.log_message(traceback.format_exc())
            self._queue = []
            self._status("Error: %s (see Log.txt)" % error)
        self.schedule_message(1, self._tick)

    def _receive(self):
        try:
            data = self._sock.recv(4096)
        except (BlockingIOError, OSError):
            return
        address, args = osc_parse(data)
        if address == "/rls/window" and len(args) >= 3:
            self._save_window(*args[-3:])
            return
        if address == "/rls/readme":
            self._open_readme()
            return
        if address == "/rls/getwindow":
            self._send_window()
            return
        if address == "/rls/getpresets":
            self._send_presets()
            return
        if address == "/rls/mpe" and args:
            self._mpe = args[-1]
            return
        if address == "/rls/tracks" and len(args) >= SLOTS:
            self._tracks = [max(1, n) - 1 for n in args[-SLOTS:]]
            return
        if address == "/rls/count" and args:
            self._count = max(1, min(SLOTS, args[-1]))
            return
        if address == "/rls/amount" and args:
            self._amount = max(0, min(100, args[-1]))
            return
        if address == "/rls/randomize" and args:
            self._report = []
            self._queue.append((self._randomize, self._tracks[args[-1]], None))
            return
        if address == "/rls/preset" and len(args) >= 2:
            self._cache = {}
            self._report = []
            self._queue = [(self._swap_preset, self._tracks[args[-2]], args[-1])]
            return
        if address != "/rls/generate" or len(args) < 2 * SLOTS:
            return
        values = args[-2 * SLOTS:]
        self._cache = {}
        self._report = []
        self._queue, used = [], set()
        for column in range(self._count):
            if not values[2 * column]:
                continue
            track = self._tracks[column]
            if track in used:  # dieselbe Spur doppelt gewaehlt: nur die erste Spalte gilt
                self._report.append("%d: selected twice" % (track + 1))
                continue
            used.add(track)
            self._queue.append((self._process, track, values[2 * column + 1]))
        self._status("Creating %d tracks..." % len(self._queue) if self._queue else "All tracks set to Keep.")
        if used:  # zuerst geschuetzte Spuren aus dem Weg raeumen
            self._queue.insert(0, (self._relocate, sorted(used), None))

    # ---------- Browser ----------

    def _walk(self, item, depth=0):
        for child in item.children:
            if child.is_loadable and child.name.lower().endswith(PRESET_ENDINGS):
                if "user library" not in str(getattr(child, "source", "")).lower():
                    yield child
            elif child.is_folder and depth < 4:
                for found in self._walk(child, depth + 1):
                    yield found

    def _presets(self, index):
        if index in self._cache:
            return self._cache[index]
        browser = self.application().browser
        label, names = CATEGORIES[index]
        items = []
        if index == ALLE:
            for other in range(ALLE):
                if other != EMPTY:
                    items.extend(self._presets(other))
        elif index == EMPTY:
            items = [c for c in browser.drums.children
                     if c.is_loadable and c.name.lower().split(".")[0] == "drum rack"]
        elif label == "Drums":
            # nur komplette Kits (oberste Ebene), keine Einzelsounds
            items = [c for c in browser.drums.children
                     if c.is_loadable and c.name.lower().endswith(".adg")]
        else:
            folders = list(browser.sounds.children)
            for folder in folders:
                if folder.name.lower() in names:
                    items.extend(self._walk(folder))
            if not items:
                self.log_message("RandomLiveSet: vorhandene Sounds-Ordner: %s"
                                 % ", ".join(f.name for f in folders))
        self._cache[index] = items
        return items

    def _instrument_presets(self, instrument, category):
        """Presets eines bestimmten Instruments, passend zur Art."""
        label, names = CATEGORIES[category]
        if instrument.can_have_drum_pads:
            return self._presets(0) if label in ("Drums", "All") else []
        device_name = instrument.class_display_name
        if instrument.can_have_chains:
            # Rack: nur eindeutig, wenn genau eine Instrumentart darin steckt
            inner = set(d.class_display_name for c in instrument.chains
                        for d in c.devices if d.type == 1)
            if len(inner) != 1:
                return []
            device_name = inner.pop()
        roots = [c for c in self.application().browser.instruments.children
                 if c.name == device_name]
        if not roots:
            return []
        if label == "All":
            return list(self._walk(roots[0]))
        found = []
        for child in roots[0].children:
            if child.is_folder and child.name.lower() in names:
                found.extend(self._walk(child))
        if not found:  # keine passenden Unterordner: ueber Namen aus "Sounds" abgleichen
            wanted = set(p.name for p in self._presets(category))
            found = [p for p in self._walk(roots[0]) if p.name in wanted]
        return found

    def _swap_preset(self, slot, category):
        label = CATEGORIES[category][0]
        tracks = self.song().tracks
        instrument = None
        if slot < len(tracks):
            instrument = next((d for d in tracks[slot].devices if d.type == 1), None)
        if instrument is None:
            self._report.append("%d: no instrument on track" % (slot + 1))
            return
        track = tracks[slot]
        if is_protected(track):
            self._report.append("%d: LS-ScaleLights, unchanged" % (slot + 1))
            return
        if instrument.class_name in PLUGIN_CLASSES:
            self._swap_vst_preset(slot, track, instrument)
            return
        presets = [p for p in self._instrument_presets(instrument, category)
                   if p.name.rsplit(".", 1)[0] != instrument.name]
        if not presets:
            self._report.append("%d: no other %s preset for %s, unchanged"
                                % (slot + 1, label, instrument.class_display_name))
            return
        preset = random.choice(presets)
        self.song().view.selected_track = track
        self.song().view.select_device(instrument)
        self.application().browser.load_item(preset)
        name = preset.name.rsplit(".", 1)[0]
        track.name = "# %s" % name
        self._report.append("%d: %s" % (slot + 1, name))

    # ---------- Externe Instrumente ----------

    def _external_list(self):
        """Namen aus external_instruments.txt (ein Name pro Zeile, # beginnt einen Kommentar)."""
        names = []
        try:
            with io.open(EXTERNAL_FILE, encoding="utf-8-sig") as handle:
                for line in handle:
                    line = line.split("#")[0].strip()
                    if line:
                        names.append(line)
        except IOError:
            self.log_message("RandomLiveSet: external_instruments.txt fehlt")
        return names

    def _external_items(self):
        """Gelistete externe Instrumente im Browser: {schluessel: item}."""
        if "ext" in self._cache:
            return self._cache["ext"]
        wanted = set(ext_key(name) for name in self._external_list())
        found = {}

        def collect(item, depth, limit):
            for child in item.children:
                if len(found) == len(wanted):
                    return
                if child.is_loadable and child.name.lower().endswith(PRESET_ENDINGS):
                    key = ext_key(child.name)
                    if key in wanted and key not in found:
                        found[key] = child
                elif child.is_folder and depth < limit:
                    collect(child, depth + 1, limit)

        browser = self.application().browser
        if wanted:
            collect(browser.instruments, 0, 4)  # gespeicherte Presets des External Instrument
        if len(found) < len(wanted):
            collect(browser.user_library, 0, 6)
        missing = sorted(name for name in self._external_list() if ext_key(name) not in found)
        if missing:
            self.log_message("RandomLiveSet: externe Instrumente nicht gefunden: %s" % ", ".join(missing))
        self._cache["ext_missing"] = missing
        self._cache["ext"] = found
        return found

    def _load_external(self, slot, attempt):
        available = [(key, item) for key, item in sorted(self._external_items().items()) if key not in self._failed]
        used = self._cache.setdefault("ext_used", set())  # Hardware laesst sich nur einmal ansteuern
        items = [item for key, item in available if key not in used]
        missing = self._cache.get("ext_missing", [])
        if missing and attempt == 0 and not self._cache.get("ext_reported"):  # Meldung nur einmal pro Lauf
            self._cache["ext_reported"] = True
            self._report.append("External Instrument preset not found in Live's browser: %s" % ", ".join(missing))
        if not items or attempt >= 5:
            if available:
                self._report.append("%d: no unused external instrument left (each one only once)" % (slot + 1))
            else:
                self._report.append("%d: no external instrument preset available (see external_instruments.txt)" % (slot + 1))
            return
        if self._mpe == 1:  # MPE laesst sich bei externen Geraeten nicht feststellen
            self._report.append("%d: external instruments skipped (MPE only)" % (slot + 1))
            return
        track = self._midi_track(slot)
        if track is None:
            self._report.append("%d: skipped (protected, group, audio track with content or device track)" % (slot + 1))
            return
        item = random.choice(items)
        used.add(ext_key(item.name))
        if attempt == 0 and self._is_empty(track):
            self._set_volume(track)
        self._clear(track)
        self.song().view.selected_track = track
        self.application().browser.load_item(item)
        self._queue[0:0] = [(self._wait, slot, None)] * 3 + [(self._check_external, slot, (item.name, attempt))]

    def _check_external(self, slot, info):
        name, attempt = info
        track = self.song().tracks[slot]
        if not any(d.type == 1 for d in track.devices):  # nicht geladen: anderes versuchen
            self._failed.add(ext_key(name))
            self._clear(track)
            self._load_external(slot, attempt + 1)
            return
        title = name.rsplit(".", 1)[0]
        instrument = next(d for d in track.devices if d.type == 1)
        self.log_message("RandomLiveSet: extern geladen: %s | Device %s (%s)" % (name, instrument.name, instrument.class_name))
        track.name = "# %s" % title
        if instrument.name.strip().lower() == "external instrument":  # Vorlage nicht angewendet
            self._report.append("%d: only an empty External Instrument was loaded, preset '%s' was not applied" % (slot + 1, title))
        else:
            self._report.append("%d: %s" % (slot + 1, title))

    # ---------- VST ----------

    def _plugin_list(self):
        """Liest vst_plugins.txt: ({name: (synthese, mpe)}, gruppen)."""
        listed, groups = {}, ["swam"]  # SWAM zaehlt bei "VST: alle" als eines
        try:
            with io.open(PLUGIN_FILE, encoding="utf-8-sig") as handle:
                for line in handle:
                    line = line.split("#")[0].strip()
                    if line.lower().startswith("gruppe:"):
                        groups.append(line[7:].strip().lower())
                    elif "=" in line:
                        name, rest = line.split("=", 1)
                        tags = [t.strip() for t in rest.split(",") if t.strip()]
                        synth = next((t for t in tags if t.lower() != "mpe"), "")
                        listed[plugin_key(name)] = (synth, any(t.lower() == "mpe" for t in tags))
                    elif line:
                        self.log_message("RandomLiveSet: Zeile ohne '=': %s" % line)
        except IOError:
            self.log_message("RandomLiveSet: vst_plugins.txt fehlt")
        return listed, groups

    def _plugin_items(self, item, depth=0):
        for child in item.children:
            if child.is_loadable and not child.is_folder:
                yield child
            elif depth < 4:
                for found in self._plugin_items(child, depth + 1):
                    yield found

    def _plugins(self, category):
        """Gelistete Plugins der Kategorie; bei mehreren Formaten VST3 vor VST2 vor AU."""
        listed, _ = self._plugin_list()
        def rank(folder):
            name = folder.name.upper()
            return 2 if not name.startswith("VST") else 0 if "3" in name else 1
        found = {}
        for folder in sorted(self.application().browser.plugins.children, key=rank):
            for item in self._plugin_items(folder):
                if plugin_key(item.name) not in found:
                    found[plugin_key(item.name)] = item
                    self._folders[plugin_key(item.name)] = folder.name
        missing = sorted(set(listed) - set(found))
        if missing:
            self.log_message("RandomLiveSet: nicht gefunden: %s" % ", ".join(missing))
        wanted = None if category >= VST_ALL else SYNTHESE[category - VST].lower()
        skip = self._non_instruments() if category == VST_ANY else ()
        if category == VST_ANY and self._kinds is None:
            self._kinds = plugindb.load(self.log_message, details=self._details)
        result = []
        for key, item in sorted(found.items()):
            if key in self._failed or (category != VST_ANY and key not in listed):
                continue
            if category == VST_ANY:
                kind = self._kinds.get(key)
                # gesperrt, Effekt, oder laut Datenbank nicht sicher ein Instrument
                # (ohne lesbare Datenbank wird wie bisher ausprobiert)
                if key in skip or kind is False or (kind is None and self._kinds and key not in listed):
                    continue
            synth, mpe = listed.get(key, ("", False))
            if wanted and synth.lower() != wanted:
                continue
            if (self._mpe == 1 and not mpe) or (self._mpe == 2 and mpe):
                continue
            result.append(item)
        return result

    def _pick_plugin(self, plugins, category):
        if category not in (VST_ALL, VST_ANY):
            return random.choice(plugins)
        _, groups = self._plugin_list()
        buckets = {}
        for item in plugins:
            key = plugin_key(item.name)
            group = next((g for g in groups if key.startswith(g)), key)
            buckets.setdefault(group, []).append(item)
        return random.choice(buckets[random.choice(sorted(buckets))])

    def _non_instruments(self):
        """Plugins, die sich frueher als Effekt herausgestellt haben."""
        try:
            with io.open(NO_INSTRUMENT_FILE, encoding="utf-8") as handle:
                return set(line.strip() for line in handle)
        except IOError:
            return set()

    def _remember_effect(self, name):
        try:
            with io.open(NO_INSTRUMENT_FILE, "a", encoding="utf-8") as handle:
                handle.write(u"%s\n" % plugin_key(name))
        except (IOError, OSError) as error:
            self.log_message("RandomLiveSet: %s" % error)

    def _clear(self, track):
        for i in reversed(range(len(track.devices))):
            track.delete_device(i)

    def _load_vst(self, slot, category, attempt):
        plugins = self._plugins(category)
        if not plugins or attempt >= (40 if category == VST_ANY else 5):
            self._report.append("%d: no suitable plug-in for %s" % (slot + 1, CATEGORIES[category][0]))
            return
        track = self._midi_track(slot)
        if track is None:
            self._report.append("%d: skipped (protected, group, audio track with content or device track)" % (slot + 1))
            return
        plugin = self._pick_plugin(plugins, category)
        if attempt == 0 and self._is_empty(track):
            self._set_volume(track)
        self._clear(track)
        self.song().view.selected_track = track
        self.application().browser.load_item(plugin)
        # Live ein paar Ticks Zeit geben, dann pruefen, was geladen wurde
        self._queue[0:0] = [(self._wait, slot, None)] * 3 + [(self._check_vst, slot, (plugin.name, category, attempt))]

    def _wait(self, slot, unused):
        pass

    def _check_vst(self, slot, info):
        name, category, attempt = info
        track = self.song().tracks[slot]
        instrument = next((d for d in track.devices if d.type == 1), None)
        if instrument is None:  # nicht geladen oder kein Instrument: anderes versuchen
            self._failed.add(plugin_key(name))
            if category == VST_ANY and list(track.devices):
                self._remember_effect(name)  # geladen, aber kein Instrument
            self._clear(track)
            self._load_vst(slot, category, attempt + 1)
            return
        if category == VST_ANY:
            key = plugin_key(name)
            self.log_message("RandomLiveSet: All Installed geladen: %s | Ordner %s | Datenbank %s"
                             % (name, self._folders.get(key, "?"), ", ".join(self._details.get(key, [])) or "-"))
        title = os.path.splitext(name)[0] if name.lower().endswith((".vst3", ".dll", ".vst")) else name
        track.name = "# %s" % title
        if len(list(instrument.presets)) > 1:
            instrument.selected_preset_index = random.randrange(len(list(instrument.presets)))

    def _swap_vst_preset(self, slot, track, instrument):
        presets = list(instrument.presets)
        if len(presets) < 2:
            self._report.append("%d: %s exposes no presets to Live" % (slot + 1, instrument.name))
            return
        current = instrument.selected_preset_index
        index = random.choice([i for i in range(len(presets)) if i != current])
        instrument.selected_preset_index = index
        track.name = "# %s" % instrument.name
        self._report.append("%d: %s" % (slot + 1, presets[index]))

    # ---------- Randomize (Stock-Devices) ----------

    def _patterns(self):
        rules = {}
        try:
            with io.open(RANDOMIZE_FILE, encoding="utf-8-sig") as handle:
                for line in handle:
                    line = line.split("#")[0].strip()
                    if "=" in line:
                        name, rest = line.split("=", 1)
                        rules[name.strip().lower()] = [p.strip().lower() for p in rest.split(",") if p.strip()]
        except IOError:
            self.log_message("RandomLiveSet: randomize_params.txt fehlt")
        return rules

    def _randomize_targets(self, device, rules):
        """Parameter eines Stock-Devices; bei Racks die belegten Makros."""
        if device.can_have_chains:
            mapped = getattr(device, "macros_mapped", ())
            macros = [device.parameters[i + 1] for i, used in enumerate(mapped) if used]
            if macros:
                return [p for p in macros if p.is_enabled]
            found = []  # Rack ohne belegte Makros: die Instrumente darin
            for chain in device.chains:
                for inner in chain.devices:
                    if inner.type == 1 or inner.can_have_chains:
                        found.extend(self._randomize_targets(inner, rules))
            return found
        if device.class_name in PLUGIN_CLASSES:
            # Live zeigt hier nur die per "Configure" gewaehlten Parameter
            # (Plugins mit hoechstens 64 Parametern: automatisch alle)
            protected = rules.get("plugin_exclude", [])
            return [p for p in list(device.parameters)[1:]
                    if p.is_enabled and not p.is_quantized
                    and not any(fnmatch.fnmatchcase(p.name.lower(), x) for x in protected)]
        kind = device.class_display_name
        if kind not in self._logged:
            self._logged.add(kind)
            self.log_message("RandomLiveSet: Parameter von %s: %s"
                             % (kind, ", ".join(p.name for p in device.parameters)))
        exclude = rules.get("exclude", [])
        usable = [p for p in list(device.parameters)[1:]  # [0] ist "Device On"
                  if p.is_enabled and not p.is_quantized
                  and not any(fnmatch.fnmatchcase(p.name.lower(), x) for x in exclude)]
        wanted = rules.get(kind.lower(), rules.get("default", []))
        chosen = [p for p in usable if any(fnmatch.fnmatchcase(p.name.lower(), x) for x in wanted)]
        chosen = chosen or usable
        by_name = dict((p.name, p) for p in device.parameters)
        off = [pattern for switch, patterns in GATES.get(kind.lower(), [])
               if switch in by_name and by_name[switch].value < 0.5
               for pattern in patterns]
        active = [p for p in chosen
                  if not any(fnmatch.fnmatchcase(p.name.lower(), x) for x in off)]
        return active or chosen

    def _randomize(self, slot, unused):
        tracks = self.song().tracks
        instrument = None
        if slot < len(tracks):
            instrument = next((d for d in tracks[slot].devices if d.type == 1), None)
        if instrument is None:
            self._report.append("%d: no instrument on track" % (slot + 1))
            return
        if is_protected(tracks[slot]):
            self._report.append("%d: LS-ScaleLights, unchanged" % (slot + 1))
            return
        targets = self._randomize_targets(instrument, self._patterns())
        plugin = instrument.class_name in PLUGIN_CLASSES
        if not targets:
            if plugin and len(instrument.parameters) <= 1:
                text = "%d: %s - no parameters configured (click Configure on the plug-in)"
            else:
                text = "%d: nothing to randomize on %s"
            self._report.append(text % (slot + 1, instrument.name))
            return
        strength = self._amount / 100.0
        for parameter in targets:
            key = (getattr(parameter, "_live_ptr", id(parameter)), instrument.name, parameter.name)
            span = parameter.max - parameter.min
            # Plugin-Preset oder Regler seit dem letzten Mal geaendert: neuer Ausgangswert
            if plugin and key in self._last and abs(parameter.value - self._last[key]) > 0.005 * span:
                del self._base[key]
            base = self._base.setdefault(key, parameter.value)
            value = base + random.uniform(-strength, strength) * span
            parameter.value = max(parameter.min, min(parameter.max, value))
            self._last[key] = parameter.value
        self._report.append("%d: randomized %d parameters (%d %%)" % (slot + 1, len(targets), self._amount))

    # ---------- Spuren ----------

    def _set_volume(self, track, db=START_VOLUME_DB):
        """Spur-Pegel auf db setzen (Suche ueber den Anzeigetext, die Kurve ist nicht linear)."""
        try:
            volume = track.mixer_device.volume
            low, high = volume.min, volume.max
            for _ in range(30):
                middle = (low + high) / 2.0
                text = volume.str_for_value(middle).replace(",", ".").replace("-inf", "-999")
                value = float(re.match(r"\s*(-?[0-9.]+)", text).group(1))
                if value > db:
                    high = middle
                else:
                    low = middle
            volume.value = (low + high) / 2.0
        except Exception:
            self.log_message("RandomLiveSet: Pegel nicht gesetzt: %s" % traceback.format_exc())

    def _is_empty(self, track):
        return (not list(track.devices)
                and not any(s.has_clip for s in track.clip_slots)
                and not list(getattr(track, "arrangement_clips", [])))

    def _midi_track(self, slot):
        song = self.song()
        while len(song.tracks) <= slot:
            song.create_midi_track(-1)
        track = song.tracks[slot]
        if track.is_foldable or is_protected(track):
            return None
        # nie die Spur leeren, auf der das Steuer-Device selbst liegt
        if any(d.name.startswith("RandomLiveSet") for d in track.devices):
            return None
        if track.has_midi_input:
            return track
        if not self._is_empty(track):
            return None
        # leere Audiospur durch eine MIDI-Spur ersetzen
        song.create_midi_track(slot)
        song.delete_track(slot + 1)
        return song.tracks[slot]

    # ---------- Geschuetzte Spuren (LS-ScaleLights) ----------

    def _relocate(self, targets, unused):
        """Verschiebt geschuetzte Spuren, die ueberschrieben wuerden, ans Ende."""
        song = self.song()
        tracks = list(song.tracks)
        hit = [i for i in targets
               if i < len(tracks) and is_protected(tracks[i]) and not tracks[i].is_foldable]
        if not hit:
            return
        last, first = max(targets), hit[0]
        # Fall 1: dahinter liegen nur geschuetzte Spuren -> davor leere Spuren
        # einfuegen. Die Spur selbst bleibt dabei unangetastet.
        if all(is_protected(t) and not getattr(t, "is_grouped", False) for t in tracks[first:]):
            for _ in range(last + 1 - first):
                song.create_midi_track(first)
            self._report.append("LS-ScaleLights -> Track %d" % (last + 2))
            return
        # Fall 2: Spur liegt dazwischen -> am Ende neu aufbauen
        while len(song.tracks) <= last:
            song.create_midi_track(-1)
        moved = []
        for index in hit:  # Positionen bleiben gleich, weil jede Luecke wieder gefuellt wird
            number = self._rebuild_at_end(index)
            if number:
                moved.append(number)
        for number in moved:
            self._report.append("LS-ScaleLights -> Track %d" % number)

    def _rebuild_at_end(self, index):
        """Kopiert die Spur ans Ende. Das Original wird erst geloescht, wenn alles geklappt hat."""
        song = self.song()
        source = song.tracks[index]
        if source.has_midi_input:
            song.create_midi_track(-1)
        else:
            song.create_audio_track(-1)
        end = len(song.tracks) - 1
        target = song.tracks[end]
        try:
            self._copy_track(source, target)
        except Exception:
            self.log_message(traceback.format_exc())
            while list(target.devices):  # bereits verschobene Devices zuruecklegen
                song.move_device(target.devices[len(target.devices) - 1], source, 0)
            song.delete_track(end)
            self._report.append("%d: could not move LS-ScaleLights (see Log.txt)"
                                % (index + 1))
            return None
        song.delete_track(index)
        song.create_midi_track(index)  # Luecke fuellen, andere Spurnummern bleiben
        return end + 1

    def _copy_track(self, source, target):
        target.name = source.name
        target.color = source.color
        for kind in ("input", "output"):
            for part in ("type", "channel"):  # Reihenfolge wichtig: erst Typ, dann Kanal
                attr = "%s_routing_%s" % (kind, part)
                wanted = getattr(source, attr).display_name
                options = getattr(target, "available_%s_routing_%ss" % (kind, part))
                match = next((o for o in options if o.display_name == wanted), None)
                if match is None:
                    raise RuntimeError("Routing nicht verfuegbar: %s" % wanted)
                setattr(target, attr, match)
        target.current_monitoring_state = source.current_monitoring_state
        mixer, new_mixer = source.mixer_device, target.mixer_device
        new_mixer.volume.value = mixer.volume.value
        new_mixer.panning.value = mixer.panning.value
        for old, new in zip(mixer.sends, new_mixer.sends):
            new.value = old.value
        target.mute = source.mute
        for i, clip_slot in enumerate(source.clip_slots):
            if clip_slot.has_clip:
                clip_slot.duplicate_clip_to(target.clip_slots[i])
        for clip in list(source.arrangement_clips):
            target.duplicate_clip_to_arrangement(clip, clip.start_time)
        song = self.song()
        count = len(source.devices)
        while list(source.devices):  # verschieben statt neu laden: Einstellungen bleiben
            before = len(source.devices)
            song.move_device(source.devices[0], target, len(target.devices))
            if len(source.devices) >= before:
                raise RuntimeError("Device liess sich nicht verschieben")
        if len(target.devices) != count:
            raise RuntimeError("Nicht alle Devices angekommen")
        if source.arm:
            target.arm = True

    def _process(self, slot, category, attempt=0):
        label = CATEGORIES[category][0]
        if category == EXT:
            self._load_external(slot, 0)
            return
        if category >= VST:
            self._load_vst(slot, category, 0)
            return
        presets = self._presets(category)
        if not presets:
            self._report.append("%d: no presets for %s" % (slot + 1, label))
            return
        track = self._midi_track(slot)
        if track is None:
            self._report.append("%d: skipped (protected, group, audio track with content or device track)" % (slot + 1))
            return
        if category == ALLE:
            usable = [i for i in range(ALLE) if i != EMPTY and self._presets(i)]
            category = random.choice(usable)
            label = CATEGORIES[category][0]
            presets = self._presets(category)
        preset = random.choice(presets)
        fresh = self._is_empty(track)  # neue (leere) Spur: Pegel setzen
        for i in reversed(range(len(track.devices))):
            track.delete_device(i)
        self.song().view.selected_track = track
        self.application().browser.load_item(preset)
        if fresh and category not in (0, EMPTY):  # Drum Racks bleiben auf 0 dB
            self._set_volume(track)
        name = preset.name.rsplit(".", 1)[0]
        track.name = "# Drum Rack" if category == EMPTY else "# %s" % name
        if self._mpe == 1 and category > EMPTY:  # Drums werden immer erstellt
            self._queue[0:0] = [(self._wait, slot, None)] * 2 + [(self._check_mpe, slot, (category, attempt))]

    def _supports_mpe(self, device):
        if device.can_have_drum_pads:
            return True
        if device.can_have_chains:
            return all(self._supports_mpe(d) for c in device.chains for d in c.devices
                       if d.type == 1 or d.can_have_chains)
        return device.class_name not in NO_MPE_CLASSES or device.name.startswith("Granulator")

    def _check_mpe(self, slot, info):
        category, attempt = info
        track = self.song().tracks[slot]
        instrument = next((d for d in track.devices if d.type == 1), None)
        if instrument is not None and self._supports_mpe(instrument):
            return
        if attempt < 10:
            self._process(slot, category, attempt + 1)
        else:
            self._report.append("%d: no MPE preset found" % (slot + 1))


def create_instance(c_instance):
    return RandomLiveSet(c_instance)
