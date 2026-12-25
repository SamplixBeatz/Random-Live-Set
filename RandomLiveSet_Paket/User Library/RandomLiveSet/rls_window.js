// rls_window.js - skaliert das Schwebefenster von RandomLiveSet.
// Gleiches Verfahren wie bei Clip Pies: Fenstergroesse regelmaessig lesen, Inhalt anpassen.
autowatch = 1;
inlets = 1;
outlets = 3;   // 0 -> thispatcher, 1 -> Skalierfaktor (live.numbox), 2 -> Position und Groesse fuer window.txt

var OBJECTS = {"label1": [[9.6, 22, 40, 20], 12.0], "track1": [[53.6, 25, 30, 15], 10.0], "type1": [[5.6, 64, 84, 18], 9.5], "vsttype1": [[5.6, 64, 84, 18], 9.5], "source1": [[5.6, 44, 84, 17], 9.5], "exttype1": [[5.6, 64, 84, 18], 9.5], "replace1": [[5.6, 90, 84, 24], 10.0], "preset1": [[5.6, 118, 84, 20], 10.0], "label2": [[104.8, 22, 40, 20], 12.0], "track2": [[148.8, 25, 30, 15], 10.0], "type2": [[100.8, 64, 84, 18], 9.5], "vsttype2": [[100.8, 64, 84, 18], 9.5], "source2": [[100.8, 44, 84, 17], 9.5], "exttype2": [[100.8, 64, 84, 18], 9.5], "replace2": [[100.8, 90, 84, 24], 10.0], "preset2": [[100.8, 118, 84, 20], 10.0], "label3": [[199.9, 22, 40, 20], 12.0], "track3": [[243.9, 25, 30, 15], 10.0], "type3": [[195.9, 64, 84, 18], 9.5], "vsttype3": [[195.9, 64, 84, 18], 9.5], "source3": [[195.9, 44, 84, 17], 9.5], "exttype3": [[195.9, 64, 84, 18], 9.5], "replace3": [[195.9, 90, 84, 24], 10.0], "preset3": [[195.9, 118, 84, 20], 10.0], "label4": [[295.1, 22, 40, 20], 12.0], "track4": [[339.1, 25, 30, 15], 10.0], "type4": [[291.1, 64, 84, 18], 9.5], "vsttype4": [[291.1, 64, 84, 18], 9.5], "source4": [[291.1, 44, 84, 17], 9.5], "exttype4": [[291.1, 64, 84, 18], 9.5], "replace4": [[291.1, 90, 84, 24], 10.0], "preset4": [[291.1, 118, 84, 20], 10.0], "label5": [[390.2, 22, 40, 20], 12.0], "track5": [[434.2, 25, 30, 15], 10.0], "type5": [[386.2, 64, 84, 18], 9.5], "vsttype5": [[386.2, 64, 84, 18], 9.5], "source5": [[386.2, 44, 84, 17], 9.5], "exttype5": [[386.2, 64, 84, 18], 9.5], "replace5": [[386.2, 90, 84, 24], 10.0], "preset5": [[386.2, 118, 84, 20], 10.0], "label6": [[485.4, 22, 40, 20], 12.0], "track6": [[529.4, 25, 30, 15], 10.0], "type6": [[481.4, 64, 84, 18], 9.5], "vsttype6": [[481.4, 64, 84, 18], 9.5], "source6": [[481.4, 44, 84, 17], 9.5], "exttype6": [[481.4, 64, 84, 18], 9.5], "replace6": [[481.4, 90, 84, 24], 10.0], "preset6": [[481.4, 118, 84, 20], 10.0], "label7": [[580.5, 22, 40, 20], 12.0], "track7": [[624.5, 25, 30, 15], 10.0], "type7": [[576.5, 64, 84, 18], 9.5], "vsttype7": [[576.5, 64, 84, 18], 9.5], "source7": [[576.5, 44, 84, 17], 9.5], "exttype7": [[576.5, 64, 84, 18], 9.5], "replace7": [[576.5, 90, 84, 24], 10.0], "preset7": [[576.5, 118, 84, 20], 10.0], "label8": [[675.7, 22, 40, 20], 12.0], "track8": [[719.7, 25, 30, 15], 10.0], "type8": [[671.7, 64, 84, 18], 9.5], "vsttype8": [[671.7, 64, 84, 18], 9.5], "source8": [[671.7, 44, 84, 17], 9.5], "exttype8": [[671.7, 64, 84, 18], 9.5], "replace8": [[671.7, 90, 84, 24], 10.0], "preset8": [[671.7, 118, 84, 20], 10.0], "label9": [[770.8, 22, 40, 20], 12.0], "track9": [[814.8, 25, 30, 15], 10.0], "type9": [[766.8, 64, 84, 18], 9.5], "vsttype9": [[766.8, 64, 84, 18], 9.5], "source9": [[766.8, 44, 84, 17], 9.5], "exttype9": [[766.8, 64, 84, 18], 9.5], "replace9": [[766.8, 90, 84, 24], 10.0], "preset9": [[766.8, 118, 84, 20], 10.0], "label10": [[866.0, 22, 40, 20], 12.0], "track10": [[910.0, 25, 30, 15], 10.0], "type10": [[862.0, 64, 84, 18], 9.5], "vsttype10": [[862.0, 64, 84, 18], 9.5], "source10": [[862.0, 44, 84, 17], 9.5], "exttype10": [[862.0, 64, 84, 18], 9.5], "replace10": [[862.0, 90, 84, 24], 10.0], "preset10": [[862.0, 118, 84, 20], 10.0], "go": [[5.6, 170, 179, 30], 10.0], "mpefilter": [[777, 177, 16, 16], null], "mpelbl": [[795, 176, 52, 18], 9.5], "all0": [[195.9, 170, 84, 30], 10.0], "all1": [[291.1, 170, 84, 30], 10.0], "presetmenu": [[856, 175, 84, 20], 9.5], "ui163": [[8, 2, 300, 20], 12.0], "cntlbl": [[660, 176, 64, 18], 9.5], "cnt": [[728, 176, 40, 18], 9.5], "sep1": [[92.7, 22, 5, 138], null], "sep2": [[187.8, 22, 5, 138], null], "sep3": [[283.0, 22, 5, 138], null], "sep4": [[378.1, 22, 5, 138], null], "sep5": [[473.2, 22, 5, 138], null], "sep6": [[568.4, 22, 5, 138], null], "sep7": [[663.6, 22, 5, 138], null], "sep8": [[758.7, 22, 5, 138], null], "sep9": [[853.9, 22, 5, 138], null], "brand": [[862, 2, 84, 20], 12.0], "randomize1": [[5.6, 140, 84, 20], 10.0], "randomize2": [[100.8, 140, 84, 20], 10.0], "randomize3": [[195.9, 140, 84, 20], 10.0], "randomize4": [[291.1, 140, 84, 20], 10.0], "randomize5": [[386.2, 140, 84, 20], 10.0], "randomize6": [[481.4, 140, 84, 20], 10.0], "randomize7": [[576.5, 140, 84, 20], 10.0], "randomize8": [[671.7, 140, 84, 20], 10.0], "randomize9": [[766.8, 140, 84, 20], 10.0], "randomize10": [[862.0, 140, 84, 20], 10.0], "amtlbl": [[483, 176, 108, 18], 9.5], "amount": [[593, 172, 58, 26], 10.0]};   // Name -> [Rechteck bei 100 %, Schriftgroesse]
var MOVING = {"1": {"go": [5.6, 170, 179, 30], "all0": [195.9, 170, 84, 30], "all1": [291.1, 170, 84, 30], "amtlbl": [483, 176, 108, 18], "amount": [593, 172, 58, 26], "cntlbl": [660, 176, 64, 18], "cnt": [728, 176, 40, 18], "mpefilter": [777, 177, 16, 16], "mpelbl": [795, 176, 52, 18], "presetmenu": [856, 175, 84, 20], "brand": [862, 2, 84, 20]}, "2": {"go": [5.6, 170, 179, 30], "all0": [195.9, 170, 84, 30], "all1": [291.1, 170, 84, 30], "amtlbl": [483, 176, 108, 18], "amount": [593, 172, 58, 26], "cntlbl": [660, 176, 64, 18], "cnt": [728, 176, 40, 18], "mpefilter": [777, 177, 16, 16], "mpelbl": [795, 176, 52, 18], "presetmenu": [856, 175, 84, 20], "brand": [862, 2, 84, 20]}, "3": {"go": [5.6, 170, 179, 30], "all0": [195.9, 170, 84, 30], "all1": [291.1, 170, 84, 30], "amtlbl": [483, 176, 108, 18], "amount": [593, 172, 58, 26], "cntlbl": [660, 176, 64, 18], "cnt": [728, 176, 40, 18], "mpefilter": [777, 177, 16, 16], "mpelbl": [795, 176, 52, 18], "presetmenu": [856, 175, 84, 20], "brand": [862, 2, 84, 20]}, "4": {"go": [5.6, 170, 179, 30], "all0": [195.9, 170, 84, 30], "all1": [291.1, 170, 84, 30], "amtlbl": [483, 176, 108, 18], "amount": [593, 172, 58, 26], "cntlbl": [660, 176, 64, 18], "cnt": [728, 176, 40, 18], "mpefilter": [777, 177, 16, 16], "mpelbl": [795, 176, 52, 18], "presetmenu": [856, 175, 84, 20], "brand": [862, 2, 84, 20]}, "5": {"go": [5.6, 170, 179, 30], "all0": [195.9, 170, 84, 30], "all1": [291.1, 170, 84, 30], "amtlbl": [483, 176, 108, 18], "amount": [593, 172, 58, 26], "cntlbl": [660, 176, 64, 18], "cnt": [728, 176, 40, 18], "mpefilter": [777, 177, 16, 16], "mpelbl": [795, 176, 52, 18], "presetmenu": [856, 175, 84, 20], "brand": [862, 2, 84, 20]}, "6": {"go": [5.6, 170, 179, 30], "all0": [195.9, 170, 84, 30], "all1": [291.1, 170, 84, 30], "amtlbl": [483, 176, 108, 18], "amount": [593, 172, 58, 26], "cntlbl": [660, 176, 64, 18], "cnt": [728, 176, 40, 18], "mpefilter": [777, 177, 16, 16], "mpelbl": [795, 176, 52, 18], "presetmenu": [856, 175, 84, 20], "brand": [862, 2, 84, 20]}, "7": {"go": [5.6, 170, 179, 30], "all0": [195.9, 170, 84, 30], "all1": [291.1, 170, 84, 30], "amtlbl": [483, 176, 108, 18], "amount": [593, 172, 58, 26], "cntlbl": [660, 176, 64, 18], "cnt": [728, 176, 40, 18], "mpefilter": [777, 177, 16, 16], "mpelbl": [795, 176, 52, 18], "presetmenu": [856, 175, 84, 20], "brand": [862, 2, 84, 20]}, "8": {"go": [5.6, 170, 179, 30], "all0": [195.9, 170, 84, 30], "all1": [291.1, 170, 84, 30], "amtlbl": [483, 176, 108, 18], "amount": [593, 172, 58, 26], "cntlbl": [660, 176, 64, 18], "cnt": [728, 176, 40, 18], "mpefilter": [777, 177, 16, 16], "mpelbl": [795, 176, 52, 18], "presetmenu": [856, 175, 84, 20], "brand": [862, 2, 84, 20]}, "9": {"go": [5.6, 170, 179, 30], "all0": [195.9, 170, 84, 30], "all1": [291.1, 170, 84, 30], "amtlbl": [483, 176, 108, 18], "amount": [593, 172, 58, 26], "cntlbl": [660, 176, 64, 18], "cnt": [728, 176, 40, 18], "mpefilter": [777, 177, 16, 16], "mpelbl": [795, 176, 52, 18], "presetmenu": [856, 175, 84, 20], "brand": [862, 2, 84, 20]}, "10": {"go": [5.6, 170, 179, 30], "all0": [195.9, 170, 84, 30], "all1": [291.1, 170, 84, 30], "amtlbl": [483, 176, 108, 18], "amount": [593, 172, 58, 26], "cntlbl": [660, 176, 64, 18], "cnt": [728, 176, 40, 18], "mpefilter": [777, 177, 16, 16], "mpelbl": [795, 176, 52, 18], "presetmenu": [856, 175, 84, 20], "brand": [862, 2, 84, 20]}};     // Spaltenzahl -> verschobene Rechtecke
var WIDTHS = {"1": 952, "2": 952, "3": 952, "4": 952, "5": 952, "6": 952, "7": 952, "8": 952, "9": 952, "10": 952};     // Spaltenzahl -> Fensterbreite bei 100 %
var HEIGHT = 209;
var TOP = 376;               // Standardposition (Oberkante des Fensterinhalts)
var columns = 10;
var factor = 1;
var task = null;
var skip = 0;                // nach eigener Groessenaenderung kurz nicht messen
var lastW = 0, lastH = 0;
var stable = 0;              // Messungen ohne Groessenaenderung
var SLOTS = 10;
var src = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0];   // Quelle je Spalte: 0 Stock, 1 VST, 2 External

function clamp(z) { return Math.max(0.6, Math.min(2.5, Math.round(z * 100) / 100)); }

var COLUMN = /^(label|track|type|vsttype|exttype|source|replace|preset|randomize)(\d+)$/;
var SEPARATOR = /^sep(\d+)$/;

function hidden(name) {   // Elemente nicht benutzter Spalten nicht mitskalieren (schneller)
    var m = COLUMN.exec(name);
    if (m) return +m[2] > columns;
    m = SEPARATOR.exec(name);
    return !!m && +m[1] >= columns;
}

function apply() {
    for (var name in OBJECTS) {
        if (hidden(name)) continue;
        var obj = this.patcher.getnamed(name);
        if (!obj) continue;
        var r = (MOVING[columns] && MOVING[columns][name]) || OBJECTS[name][0];
        obj.setattr("presentation_rect", [r[0] * factor, r[1] * factor, r[2] * factor, r[3] * factor]);
        if (OBJECTS[name][1]) obj.setattr("fontsize", OBJECTS[name][1] * factor);
    }
}

function resizeWindow() {
    var most = screenLimit();                                     // nie groesser als der Bildschirm
    if (factor > most) {
        factor = most;
        apply();
        outlet(1, factor);
    }
    var w = Math.round(WIDTHS[columns] * factor), h = Math.round(HEIGHT * factor);
    var left = posX > UNSET && posX < 6000 ? posX : Math.max(0, Math.min(343, 1466 - w));
    var top = posY > UNSET && posY < 4000 ? posY : TOP;
    curX = left;
    curY = top;
    calibrate = true;
    outlet(0, "window", "size", left, top, left + w, top + h);
    outlet(0, "window", "exec");
    lastW = w;
    lastH = h;
    skip = 3;
}

function screenLimit() {   // nie breiter als der Bildschirm
    return Math.floor(100 * Math.min(1466 / WIDTHS[columns], 560 / HEIGHT)) / 100;
}

// Waehrend des Ziehens wird nur die Groesse gelesen (billig), nichts neu gezeichnet. Steht die
// Groesse kurz still (Maus losgelassen), wird der Inhalt einmal skaliert und das Fenster auf das
// feste Seitenverhaeltnis gebracht.
var changed = false;         // Groesse wurde veraendert, Inhalt noch nicht angepasst

var UNSET = -10000;          // "noch keine Position gemerkt"
var posX = UNSET, posY = UNSET;   // gemerkte Position (global, aus window.txt)
var curX = 0, curY = 0;      // zuletzt selbst gesetzte Position
var offX = 0, offY = 0;      // Abweichung zwischen gesetzter und gemessener Position
var calibrate = false;
var saved = 0;               // zuletzt gespeicherter Skalierfaktor
var lastX = 0, lastY = 0;

// Gespeicherte Position und Groesse aus window.txt (kommt vom Remote Script)
function winpos(x, y, percent) {
    if (x > -5000 && x < 8000 && y > -2000 && y < 5000) { posX = x; posY = y; }
    if (percent >= 60 && percent <= 250) {
        factor = Math.min(clamp(percent / 100), screenLimit());
        apply();
        outlet(1, factor);
    }
    if (task && task.running) resizeWindow();
}

function poll() {
    var wind = this.patcher.wind;
    if (!wind || !wind.visible) return;
    var size = wind.size, loc = wind.location;
    if (skip > 0) { skip--; lastW = size[0]; lastH = size[1]; return; }
    if (calibrate) {   // einmal messen, wo Live das Fenster nach dem Setzen wirklich hinstellt
        calibrate = false;
        offX = loc[0] - curX;
        offY = loc[1] - curY;
        lastX = loc[0];
        lastY = loc[1];
        return;
    }
    if (size[0] !== lastW || size[1] !== lastH || loc[0] !== lastX || loc[1] !== lastY) {
        lastW = size[0];
        lastH = size[1];
        lastX = loc[0];
        lastY = loc[1];
        stable = 0;
        changed = true;
        return;
    }
    if (!changed || ++stable !== 3) return;
    changed = false;
    var zw = lastW / WIDTHS[columns], zh = lastH / HEIGHT;
    var z = Math.min(clamp(Math.abs(zw - factor) >= Math.abs(zh - factor) ? zw : zh), screenLimit());
    if (z !== factor) {
        factor = z;
        apply();
        outlet(1, factor);
    }
    var w = Math.round(WIDTHS[columns] * factor), h = Math.round(HEIGHT * factor);
    if (w !== lastW || h !== lastH) {
        wind.size = [w, h];
        lastW = w;
        lastH = h;
        skip = 2;
    }
    var x = lastX - offX, y = lastY - offY;   // Position und Groesse global merken (window.txt)
    if (x !== posX || y !== posY || z !== saved) {
        posX = curX = x;
        posY = curY = y;
        saved = z;
        outlet(2, posX, posY, Math.round(factor * 100));
    }
}
function show() {
    hide();
    var opener = new Task(function () {
        outlet(0, "window", "flags", "grow");
        outlet(0, "window", "flags", "float");
        visibility();
        apply();
        resizeWindow();
        task = new Task(poll, this);
        task.interval = 50;
        task.repeat();
    }, this);
    task = opener;
    opener.schedule(300);
}

function hide() {
    if (task) { task.cancel(); task = null; }
}

function visibility() {
    function set(name, on) { outlet(0, "script", on ? "show" : "hide", name); }
    for (var s = 0; s < SLOTS; s++) {
        var used = s < columns;
        set("label" + (s + 1), used);
        set("track" + (s + 1), used);
        set("source" + (s + 1), used);
        set("type" + (s + 1), used && src[s] === 0);
        set("vsttype" + (s + 1), used && src[s] === 1);
        set("exttype" + (s + 1), used && src[s] === 2);
        set("replace" + (s + 1), used);
        set("preset" + (s + 1), used && src[s] === 0);      // Plugins geben meist keine Presets an Live
        set("randomize" + (s + 1), used && src[s] !== 2);   // bei externen Instrumenten sinnlos
        if (s > 0) set("sep" + s, used);
    }
}

function source(column, value) {
    src[column] = value === 1 || value === 2 ? value : 0;
    visibility();
}

function count(n) {
    columns = Math.max(1, Math.min(SLOTS, Math.floor(n)));   // Fensterbreite bleibt gleich
    visibility();
    apply();
}

function scale(z) {
    z = clamp(z);
    if (Math.abs(z - factor) < 0.001) return;
    factor = z;
    apply();
    if (task && task.running) resizeWindow();
}

// ---------- Presets (Liste kommt aus presets.txt ueber das Remote Script) ----------
var DEFAULT_STOCK = [0, 2, 8, 5, 4, 9, 7, 3, 11, 6];   // Stock-Standardart je Spalte
var presets = [];

function put(name, type, value) {
    var obj = this.patcher.getnamed(name);
    if (obj) obj.message(type, value);
}

function clearpresets() {
    presets = [];
    var menu = this.patcher.getnamed("presetmenu");
    if (!menu) return;
    menu.message("clear");
    menu.message("append", "Preset...");
}

// defpreset Nummer Spalten Staerke MPE (Quelle Art) x 10 Name...
function defpreset() {
    var a = arrayfromargs(arguments);
    if (a.length < 4 + 2 * SLOTS + 1) return;
    var cells = [];
    for (var s = 0; s < SLOTS; s++) cells.push([a[4 + 2 * s], a[5 + 2 * s]]);
    var name = a.slice(4 + 2 * SLOTS).join(" ");
    presets[a[0]] = {tracks: a[1], amount: a[2], mpe: a[3], cells: cells};
    var menu = this.patcher.getnamed("presetmenu");
    if (menu) menu.message("append", name);
}

function applypreset(item) {
    var p = presets[item - 1];   // Eintrag 0 des Menues ist die Ueberschrift
    if (!p) return;
    put("cnt", "int", p.tracks - 1);
    put("amount", "float", p.amount);
    put("mpefilter", "int", p.mpe);
    for (var s = 0; s < SLOTS; s++) {
        var kind = p.cells[s][0];   // 0 Stock, 1 VST, 2 External, 3 Zufall
        var index = p.cells[s][1];
        if (kind === 3) {           // zufaellig: Stock "All" (13), VST "All (List)" (9) oder External
            kind = Math.floor(Math.random() * 3);
            index = [13, 9, 0][kind];
        }
        put("type" + (s + 1), "int", kind === 0 ? index : DEFAULT_STOCK[s]);
        put("vsttype" + (s + 1), "int", kind === 1 ? index : 0);
        put("source" + (s + 1), "int", kind);   // zuletzt: loest die Zusammenfuehrung aus
    }
}

function notifydeleted() { hide(); }
