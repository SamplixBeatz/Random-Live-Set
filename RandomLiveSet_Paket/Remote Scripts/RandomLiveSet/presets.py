# Liest presets.txt (Voreinstellungen fuer das Fenster) und wandelt sie in Menue-Nummern um.
from __future__ import absolute_import
import io
import re

SLOTS = 10
# Reihenfolge wie die Menues im Device
STOCK = ["Drums", "Drums (Empty)", "Bass", "Brass", "Guitar & Plucked", "Lead", "Mallets", "Pad",
         "Piano & Keys", "Strings", "Voice", "Woodwind", "Ambience & FX", "All"]
VST = ["All Installed", "Keys", "Analog", "Wavetable", "FM-Digital", "Sampler", "Hybrid", "Acoustic",
       "Experimental", "All (List)"]
EXTERNAL = ["All (List)"]
DEFAULT_STOCK = ["Drums", "Bass", "Piano & Keys", "Lead", "Guitar & Plucked", "Strings", "Pad", "Brass",
                 "Woodwind", "Mallets"]
ALIASES = {"experimentel": "experimental", "experimentell": "experimental", "acoustic instruments": "acoustic",
           "piano and keys": "piano & keys", "guitar and plucked": "guitar & plucked",
           "ambience and fx": "ambience & fx", "all stock": "all", "drums empty": "drums (empty)",
           "all list": "all (list)", "all installed": "all installed", "fm digital": "fm-digital"}

BUILTIN = """
[Stock]
tracks = 10
amount = 25
mpe = no

[Stock random]
tracks = 10
amount = 25
mpe = no
track 1 = Stock: Drums
track 2-10 = Stock: All

[VST]
tracks = 10
amount = 25
mpe = no
track 1 = Stock: Drums
track 2 = VST: Keys
track 3 = VST: Analog
track 4 = VST: Analog
track 5 = VST: Wavetable
track 6 = VST: FM-Digital
track 7 = VST: Hybrid
track 8 = VST: Acoustic
track 9 = VST: Acoustic
track 10 = VST: Experimental

[VST random]
tracks = 10
amount = 25
mpe = no
track 1 = Stock: Drums
track 2-10 = VST: All Installed

[VST random List]
tracks = 10
amount = 25
mpe = no
track 1 = Stock: Drums
track 2-10 = VST: All (List)

[External random]
tracks = 10
amount = 25
mpe = no
track 1 = Stock: Drums
track 2-10 = External: All (List)

[One Track]
tracks = 1
amount = 25
mpe = no
track 1 = VST: All Installed

[Random all]
tracks = 10
amount = 25
mpe = no
track 1 = Stock: Drums
track 2-10 = Random
"""


def _find(names, text):
    key = re.sub(r"\s+", " ", text.strip().lower())
    key = ALIASES.get(key, key)
    for index, name in enumerate(names):
        if name.lower() == key:
            return index
    return None


def parse(text, log=None):
    """Liste von Presets; je Spalte (Quelle 0 Stock / 1 VST / 2 External, Menuenummer)."""
    log = log or (lambda message: None)
    result, current = [], None
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#")[0].strip()
        if not line:
            continue
        head = re.match(r"^\[(.+)\]$", line)
        if head:
            current = {"name": head.group(1).strip(), "tracks": 10, "amount": 25, "mpe": 0,
                       "cells": [(0, _find(STOCK, name)) for name in DEFAULT_STOCK]}
            result.append(current)
            continue
        if current is None or "=" not in line:
            log("RandomLiveSet: presets.txt Zeile %d ignoriert: %s" % (number, raw.strip()))
            continue
        key, value = [part.strip() for part in line.split("=", 1)]
        key = key.lower()
        try:
            if key == "tracks":
                current["tracks"] = max(1, min(SLOTS, int(value)))
            elif key == "amount":
                current["amount"] = max(0, min(100, int(float(value.replace("%", "")))))
            elif key == "mpe":
                current["mpe"] = 1 if value.lower() in ("1", "yes", "ja", "true", "on") else 0
            elif key.startswith("track"):
                span = re.match(r"^track\s*(\d+)(?:\s*-\s*(\d+))?$", key)
                first, last = int(span.group(1)), int(span.group(2) or span.group(1))
                kind, _, category = value.partition(":")
                kind = kind.strip().lower()
                if kind == "random":  # Quelle wird beim Waehlen des Presets im Fenster ausgewuerfelt
                    for slot in range(first, last + 1):
                        if 1 <= slot <= SLOTS:
                            current["cells"][slot - 1] = (3, 0)
                    continue
                if kind not in ("stock", "vst", "external"):
                    raise ValueError("Art muss Stock, VST oder External sein")
                names = {"stock": STOCK, "vst": VST, "external": EXTERNAL}[kind]
                index = _find(names, category)
                if index is None:
                    raise ValueError("unbekannte Kategorie '%s'" % category.strip())
                for slot in range(first, last + 1):
                    if 1 <= slot <= SLOTS:
                        current["cells"][slot - 1] = ({"stock": 0, "vst": 1, "external": 2}[kind], index)
            else:
                raise ValueError("unbekannter Schluessel")
        except (ValueError, AttributeError) as error:
            log("RandomLiveSet: presets.txt Zeile %d ignoriert (%s): %s" % (number, error, raw.strip()))
    return result


def load(path, log=None):
    try:
        with io.open(path, encoding="utf-8-sig") as handle:
            presets = parse(handle.read(), log)
    except IOError:
        presets = []
        if log:
            log("RandomLiveSet: presets.txt fehlt, eingebaute Presets")
    return presets or parse(BUILTIN)
