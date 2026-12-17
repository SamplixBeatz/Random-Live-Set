# Liest aus Lives Plugin-Datenbank, ob ein Plugin Instrument oder Audio-Effekt ist
# (die Angabe "Function" im Browser). Nur lesend.
from __future__ import absolute_import
import glob
import io
import os
import re
import struct

FOLDERS = [
    "~/Library/Application Support/Ableton/Live Database",       # macOS
    os.path.join(os.environ.get("LOCALAPPDATA", "~/AppData/Local"), "Ableton", "Live Database"),  # Windows
]
FOLDER = FOLDERS[0]


def _varint(data, pos):
    value = 0
    for i in range(9):
        byte = data[pos + i]
        if i == 8:
            return (value << 8) | byte, pos + 9
        value = (value << 7) | (byte & 0x7f)
        if byte < 0x80:
            return value, pos + i + 1


class _Reader(object):
    """Minimaler SQLite-Leser fuer den Fall, dass Lives Python kein sqlite3 hat."""

    def __init__(self, path):
        with io.open(path, "rb") as handle:
            self.data = handle.read()
        size = struct.unpack(">H", self.data[16:18])[0]
        self.size = 65536 if size == 1 else size
        self.usable = self.size - self.data[20]

    def records(self, number):
        start = (number - 1) * self.size
        page = self.data[start:start + self.size]
        head = 100 if number == 1 else 0
        kind = page[head]
        count = struct.unpack(">H", page[head + 3:head + 5])[0]
        pointers = head + (12 if kind == 5 else 8)
        for i in range(count):
            cell = struct.unpack(">H", page[pointers + 2 * i:pointers + 2 * i + 2])[0]
            if kind == 5:
                for record in self.records(struct.unpack(">I", page[cell:cell + 4])[0]):
                    yield record
            elif kind == 13:
                yield self._record(page, cell)
        if kind == 5:
            for record in self.records(struct.unpack(">I", page[head + 8:head + 12])[0]):
                yield record

    def _record(self, page, pos):
        length, pos = _varint(page, pos)
        _, pos = _varint(page, pos)  # rowid
        limit = self.usable - 35
        if length <= limit:
            payload = page[pos:pos + length]
        else:  # Rest liegt auf Ueberlaufseiten
            minimum = (self.usable - 12) * 32 // 255 - 23
            local = minimum + (length - minimum) % (self.usable - 4)
            if local > limit:
                local = minimum
            payload = page[pos:pos + local]
            overflow = struct.unpack(">I", page[pos + local:pos + local + 4])[0]
            while overflow and len(payload) < length:
                start = (overflow - 1) * self.size
                overflow = struct.unpack(">I", self.data[start:start + 4])[0]
                payload += self.data[start + 4:start + min(self.usable, 4 + length - len(payload))]
        header, at = _varint(payload, 0)
        types = []
        while at < header:
            kind, at = _varint(payload, at)
            types.append(kind)
        values, body = [], header
        for kind in types:
            if kind >= 12:
                size = (kind - 12) // 2
                raw = payload[body:body + size]
                values.append(raw.decode("utf-8", "replace") if kind % 2 else raw)
            else:
                size = (0, 1, 2, 3, 4, 6, 8, 8, 0, 0, 0, 0)[kind]
                values.append(None if kind == 0 else kind - 8 if kind in (8, 9)
                              else int.from_bytes(payload[body:body + size], "big", signed=True))
            body += size
        return values


def _rows_without_sqlite(path):
    reader = _Reader(path)
    for record in reader.records(1):
        if record[0] == "table" and record[1] == "plugins":
            sql = record[4]
            inner = sql[sql.index("(") + 1:sql.rindex(")")]
            inner = re.sub(r"\([^()]*\)", "", inner)
            columns = [part.split()[0].strip('"`[]') for part in inner.split(",") if part.strip()]
            for row in reader.records(record[3]):
                yield dict(zip(columns, row))


def _rows(path, log):
    try:
        import sqlite3
        connection = sqlite3.connect("file:%s?mode=ro" % path.replace("?", "%3f"), uri=True, timeout=1)
        try:
            cursor = connection.execute("SELECT * FROM plugins")
            columns = [c[0] for c in cursor.description]
            return [dict(zip(columns, row)) for row in cursor]
        finally:
            connection.close()
    except Exception as error:
        log("RandomLiveSet: sqlite3 nicht nutzbar (%s), lese Datei direkt" % error)
        return list(_rows_without_sqlite(path))


def classify(row):
    """True = Instrument, False = Effekt, None = unbekannt."""
    parts = (row.get("dev_identifier") or "").lower().split(":")
    if "instr" in parts:
        return True
    if "audiofx" in parts or "midifx" in parts:
        return False
    tags = (row.get("subcategories") or "").lower().split("|")
    if "instrument" in tags:
        return True
    if "fx" in tags:
        return False
    return None


def load(log, folder=None, details=None):
    """{plugin-name klein: True/False}. Instrument gewinnt, falls ein Name beides hat."""
    result = {}
    files = []
    for path in ([folder] if folder else FOLDERS):
        files += glob.glob(os.path.join(os.path.expanduser(path), "Live-plugins-*.db"))
    if not files:
        log("RandomLiveSet: Plugin-Datenbank nicht gefunden")
        return result
    try:
        for row in _rows(max(files, key=os.path.getmtime), log):
            name, kind = row.get("name"), classify(row)
            if name and details is not None:  # fuer die Diagnose im Log
                details.setdefault(name.strip().lower(), []).append(row.get("dev_identifier") or "?")
            if name and kind is not None:
                key = name.strip().lower()
                result[key] = kind or result.get(key, False)
    except Exception as error:
        log("RandomLiveSet: Plugin-Datenbank nicht lesbar: %s" % error)
    log("RandomLiveSet: Plugin-Datenbank: %d Instrumente, %d Effekte"
        % (sum(1 for v in result.values() if v), sum(1 for v in result.values() if not v)))
    return result
