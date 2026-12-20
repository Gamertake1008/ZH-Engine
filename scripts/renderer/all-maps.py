"""Captures every multiplayer map (with --campaign the other maps) without a mouse click, to compare two game builds.

Goal (Direct3D 11 port, Weg Schritt 7): the Direct3D 8 exe and the Direct3D 11 exe must draw
every map the same. Recorded replays cover only the maps somebody played. This script needs
no recorded game and no engine change: it writes one synthetic replay per map and lets the
existing replay playback and frame capture (-replay, -captureFrames) do the rest.

The synthetic replay
  - Header and game options like a skirmish replay: the map (path, CRC and size from
    MapCache.ini), a fixed random seed, slot 0 a human observer, slots 1 and 2 easy AIs with
    random faction and start position (the seed fixes them). The AIs keep the game running
    and put buildings and units on the map.
  - No MSG_LOGIC_CRC, so playback never compares a logic CRC.
  - One MSG_SET_REPLAY_CAMERA per logic frame, sent by the observer in slot 0. Observer slots
    see the whole map (GameLogic::startNewGame reveals it permanently), so there is no shroud
    in the pictures. With -captureFrames playback follows the camera of the message player
    (GameLogic::onSetReplayCamera). The built-in "ReplayObserver" player cannot send the
    camera: ControlBar::setObserverLookAtPlayer treats it as "nobody", so its camera messages
    are never applied.
  - The camera stands HOLD frames on each point and the picture is taken on the last of them.
    Points: every start position, then a 3 x 3 grid over the map extent.

The player index of slot 0 depends on the map: player 0 is neutral, then the map sides a
skirmish keeps (SidesList::prepareForMP_or_Skirmish keeps FactionCivilian sides), then one
player per occupied slot. The script reads the map's SidesList chunk and repeats that rule.

Campaign maps (--campaign): the other maps of MapsZH.big and ZH_Generals\\maps.big (campaign,
generals challenge, shell and test maps), loaded the same way as a skirmish. A campaign map
has one start position, so it gets one AI. The skirmish drops the mission sides with their
units and scripts; terrain, water (also the water grid of CHI03, GLA01 and USA06: waypoint
WaveGuide1 and GameData VertexWaterAvailableMaps), trees, props and civilian sides stay.
The mission itself cannot be played without a mouse click in a release exe:
  - -file <map> starts GAME_SINGLE_PLAYER, but CommandLine.cpp knows it only in RTS_DEBUG builds.
  - A replay without occupied slots keeps the mission sides and runs the scripts, but playback
    makes "ReplayObserver" the local player: the scripts give the units of <local player> to
    it, the mission is lost after one or two minutes, and with PlayerObserverEnabled (on unless
    Options.ini says no) the view shows the shroud of the camera player, which is black.

Usage (Windows, Python 3.8+):
  python all-maps.py make    --game-dir D:\\ZH-Engine-Test [--maps "bitter winter,lights out"] [--campaign]
  python all-maps.py capture --game-dir D:\\ZH-Engine-Test --exe generalszh-dx8-8ae035f9b.exe --out C:\\shots\\dx8 [--campaign]
  python all-maps.py capture --game-dir D:\\ZH-Engine-Test --exe generalszh.exe --out C:\\shots\\dx11 [--campaign]
           (the Direct3D 8 exe is the last one built before the renderer was deleted, dx11 8ae035f9b)
  python all-maps.py compare --a C:\\shots\\dx8 --b C:\\shots\\dx11 --imagediff build\\win32\\Core\\Release\\imagediff.exe

make     writes <user data>\\Replays\\all-maps\\<map>.rep and all-maps.json (capture frames),
         with --campaign into Replays\\all-maps-campaign.
capture  plays every replay with one exe and saves <out>\\<map>\\frame_NNNNNN.bmp.
compare  compares two capture folders picture by picture (exit code = number of differences).
"""

import argparse
import ctypes
import datetime
import json
import os
import re
import struct
import subprocess
import sys

REPLAY_SUBDIR = "all-maps"
CAMPAIGN_SUBDIR = "all-maps-campaign"  # own folder, so the multiplayer manifest stays
CAMPAIGN_ARCHIVES = "MapsZH.big,ZH_Generals\\maps.big"
MANIFEST = "all-maps.json"

# GameMessage::Type (MessageStream.h): MSG_BEGIN_NETWORK_MESSAGES = 1000.
MSG_SET_REPLAY_CAMERA = 1092
# GameMessageArgumentDataType (MessageStream.h)
ARG_INTEGER, ARG_REAL, ARG_LOCATION, ARG_PIXEL = 0, 1, 6, 7
# GameMode GAME_SKIRMISH, as written by a skirmish recording.
GAME_SKIRMISH = 2

SEED = 20261207
FIRST_CAPTURE = 60  # logic frame of the first picture (2 s): the game has settled after loading
HOLD = 10           # logic frames per camera point
CAMERA_ANGLE = 0.0  # camera of a recorded skirmish replay (default view)
CAMERA_PITCH = 0.654
CAMERA_ZOOM = 1.0
CURSOR_NONE = 0     # Mouse::NONE: no cursor in the picture


# ---------------------------------------------------------------------------------------------
# Archives and maps

def big_entries(path):
    """Yields (name, offset, size) of a BIG archive."""
    with open(path, "rb") as f:
        head = f.read(16)
        if head[:4] not in (b"BIGF", b"BIG4"):
            return
        count, = struct.unpack(">I", head[8:12])
        for _ in range(count):
            off, size = struct.unpack(">II", f.read(8))
            name = bytearray()
            while (c := f.read(1)) != b"\0":
                name += c
            yield name.decode("latin-1"), off, size


def read_entry(path, off, size):
    with open(path, "rb") as f:
        f.seek(off)
        return f.read(size)


def refpack(src):
    """Decompresses RefPack (EA) data."""
    flags = src[0]
    pos = 2
    n = 4 if flags & 0x80 else 3
    if flags & 0x01:
        pos += n
    size = int.from_bytes(src[pos:pos + n], "big")
    pos += n
    out = bytearray()
    while pos < len(src):
        b0 = src[pos]; pos += 1
        if b0 < 0x80:
            b1 = src[pos]; pos += 1
            plain = b0 & 3; length = ((b0 & 0x1C) >> 2) + 3; off = ((b0 & 0x60) << 3) + b1 + 1
        elif b0 < 0xC0:
            b1, b2 = src[pos], src[pos + 1]; pos += 2
            plain = b1 >> 6; length = (b0 & 0x3F) + 4; off = ((b1 & 0x3F) << 8) + b2 + 1
        elif b0 < 0xE0:
            b1, b2, b3 = src[pos:pos + 3]; pos += 3
            plain = b0 & 3; length = ((b0 & 0x0C) << 6) + b3 + 5; off = ((b0 & 0x10) << 12) + (b1 << 8) + b2 + 1
        elif b0 < 0xFC:
            plain = ((b0 & 0x1F) << 2) + 4; length = 0; off = 0
        else:
            plain = b0 & 3; length = 0; off = 0
        out += src[pos:pos + plain]; pos += plain
        for _ in range(length):
            out.append(out[-off])
        if b0 >= 0xFC:
            break
    if len(out) != size:
        raise ValueError(f"RefPack: {len(out)} statt {size} Bytes")
    return bytes(out)


class ChunkReader:
    """Reads the DataChunk format of .map files (CkMp)."""

    def __init__(self, data):
        if data[:4] == b"EAR\0":
            data = refpack(data[8:])
        if data[:4] != b"CkMp":
            raise ValueError("keine CkMp-Datei")
        self.d = data
        self.p = 4
        self.names = {}
        for _ in range(self.i32()):
            n = self.u8()
            name = self.d[self.p:self.p + n].decode("latin-1")
            self.p += n
            self.names[self.i32()] = name

    def i32(self):
        v, = struct.unpack_from("<i", self.d, self.p); self.p += 4; return v

    def u16(self):
        v, = struct.unpack_from("<H", self.d, self.p); self.p += 2; return v

    def u8(self):
        v = self.d[self.p]; self.p += 1; return v

    def astr(self):
        n = self.u16(); s = self.d[self.p:self.p + n].decode("latin-1"); self.p += n; return s

    def ustr(self):
        n = self.u16(); s = self.d[self.p:self.p + 2 * n].decode("utf-16-le"); self.p += 2 * n; return s

    def dict(self):
        out = {}
        for _ in range(self.u16()):
            key_type = self.i32()
            kind = key_type & 0xFF
            key = self.names.get(key_type >> 8, str(key_type >> 8))
            if kind == 0: value = self.u8()
            elif kind == 1: value = self.i32()
            elif kind == 2: value = struct.unpack_from("<f", self.d, self.p)[0]; self.p += 4
            elif kind == 3: value = self.astr()
            elif kind == 4: value = self.ustr()
            else: raise ValueError(f"Dict-Typ {kind}")
            out[key] = value
        return out

    def top_chunks(self):
        """Yields (name, version, start, size) of the top level chunks."""
        while self.p + 10 <= len(self.d):
            cid = self.i32(); version = self.u16(); size = self.i32(); start = self.p
            yield self.names.get(cid), version, start, size
            self.p = start + size


def map_sides(map_data):
    """Returns [(playerName, playerFaction)] of the map's SidesList chunk."""
    r = ChunkReader(map_data)
    for name, version, _, _ in r.top_chunks():
        if name != "SidesList":
            continue
        sides = []
        for _ in range(r.i32()):
            d = r.dict()
            sides.append((d.get("playerName", ""), d.get("playerFaction", "")))
            for _ in range(r.i32()):  # build list
                r.astr(); r.astr()
                r.p += 4 * 4 + 1 + 4  # location, angle, initially built, rebuilds
                if version >= 3:
                    r.astr(); r.p += 4 + 3  # script, health, whiner/unsellable/repairable
        return sides
    raise ValueError("kein SidesList-Abschnitt")


def kept_map_players(sides):
    """Number of map players left in a skirmish (SidesList::prepareForMP_or_Skirmish)."""
    kept = list(sides)
    i = 0
    while i < len(kept):
        if kept[i][1] == "FactionCivilian":
            i += 1
            continue
        if len(kept) == 1:
            break
        del kept[i]
    # PlayerList::newGame skips the side without a name (neutral, player 0 exists already).
    return sum(1 for name, _ in kept if name)


def parse_coord(text):
    m = re.match(r"X:([-\d.]+)\s+Y:([-\d.]+)\s+Z:([-\d.]+)", text.strip())
    return tuple(float(v) for v in m.groups())


def decode_cache_name(name):
    # MapCache.ini writes the map path with _XX escapes (_5C = backslash, _20 = space).
    return re.sub(r"_([0-9A-Fa-f]{2})", lambda m: chr(int(m.group(1), 16)), name)


def find_maps(game_dir, archives, campaign=False):
    """Reads MapCache.ini and the map files from the given archives of the game folder.

    Multiplayer maps, or with campaign=True the others (campaign, generals challenge, shell
    maps). A map in several archives counts once, from the first archive that holds its file
    (the game's file system takes the Zero Hour archives first, ZH_Generals only as fallback);
    its MapCache entry comes from the same archive when that archive has one."""
    caches = []  # one {path: entry} per archive
    files = {}
    for archive in archives:
        maps = {}
        caches.append(maps)
        path = os.path.join(game_dir, archive)
        if not os.path.isfile(path):
            raise SystemExit(f"Archiv fehlt: {path}")
        for name, off, size in big_entries(path):
            low = name.lower().replace("/", "\\")
            if low.endswith("\\mapcache.ini"):
                text = read_entry(path, off, size).decode("latin-1")
                for block in re.findall(r"(?ims)^MapCache\s+(\S+)\s*$(.*?)^End", text):
                    entry = {"path": decode_cache_name(block[0]).lower()}
                    for line in block[1].splitlines():
                        if "=" not in line:
                            continue
                        key, value = (s.strip() for s in line.split("=", 1))
                        if key.startswith("Player_") and key.endswith("_Start"):
                            entry.setdefault("starts", []).append(parse_coord(value))
                        elif key in ("extentMin", "extentMax"):
                            entry[key] = parse_coord(value)
                        elif key in ("fileSize", "fileCRC", "numPlayers"):
                            entry[key] = int(value)
                        elif key in ("isMultiplayer", "isOfficial"):
                            entry[key] = value.lower() == "yes"
                    maps[entry["path"]] = entry
            elif low.endswith(".map"):
                files.setdefault(low, (path, off, size, len(caches) - 1))
    result = []
    for key in sorted(files):
        path, off, size, own = files[key]
        entry = caches[own].get(key) or next((c[key] for c in caches if key in c), None)
        if entry is None or bool(entry.get("isMultiplayer")) == campaign:
            continue
        result.append(dict(entry, file=(path, off, size)))
    return result


# ---------------------------------------------------------------------------------------------
# Replay writing

def user_data_dir():
    """<My Documents>\\Command and Conquer Generals Zero Hour Data (GlobalData::getPath_UserData)."""
    buf = ctypes.create_unicode_buffer(260)
    ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf)  # CSIDL_PERSONAL
    return os.path.join(buf.value, "Command and Conquer Generals Zero Hour Data")


def wide(text):
    return text.encode("utf-16-le") + b"\0\0"


def camera_points(entry):
    """Start positions, then a 3 x 3 grid over the map extent."""
    points = [(x, y) for x, y, _ in entry.get("starts", [])]
    (x0, y0, _), (x1, y1, _) = entry["extentMin"], entry["extentMax"]
    for fy in (1 / 6, 1 / 2, 5 / 6):
        for fx in (1 / 6, 1 / 2, 5 / 6):
            points.append((x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy))
    return points


def build_replay(entry, camera_player, version):
    """Returns (replay bytes, capture frames)."""
    map_dir = os.path.dirname(entry["path"])  # maps\bitter winter
    portable = map_dir.replace("\\", "/")
    # Two easy AIs with random start positions; a campaign map has one start position
    # (Player_1_Start), so it gets one AI.
    ais = min(2, len(entry.get("starts", [])))
    slots = (["HKamera,0,0,TT,-1,-2,-1,-1,1"]  # human observer (PlayerTemplate -2)
             + ["CE,-1,-1,-1,-1"] * ais + ["X"] * (7 - ais))
    options = (f"US=0;M=00{portable};MC={entry['fileCRC'] & 0xFFFFFFFF:X};MS={entry['fileSize']};"
               f"SD={SEED};C=100;SR=0;SC=10000;O=N;S={':'.join(slots)}:;")

    points = camera_points(entry)
    captures = [FIRST_CAPTURE + i * HOLD for i in range(len(points))]
    last = captures[-1]

    head = bytearray(b"GENREP")
    head += struct.pack("<III", 0, 0, last)
    head += bytes(2 + 8)  # desync, quit early, disconnects
    head += wide(f"alle Karten: {map_dir.split(chr(92))[-1]}")
    head += struct.pack("<8H", 2026, 12, 1, 7, 0, 0, 0, 0)  # SYSTEMTIME
    head += wide(version["string"]) + wide(version["time"])
    head += struct.pack("<III", version["number"], version["exeCRC"], version["iniCRC"])
    head += options.encode("latin-1") + b"\0"
    head += b"0\0"  # local slot
    head += struct.pack("<iiii", 0, GAME_SKIRMISH, 0, 30)  # difficulty, mode, rank points, max FPS

    body = bytearray()
    point = 0
    for frame in range(last + 1):
        while captures[point] < frame:
            point += 1
        x, y = points[point]
        body += struct.pack("<Iii", frame, MSG_SET_REPLAY_CAMERA, camera_player)
        body += bytes([4, ARG_LOCATION, 1, ARG_REAL, 3, ARG_INTEGER, 1, ARG_PIXEL, 1])
        body += struct.pack("<fff", x, y, 0.0)
        body += struct.pack("<fff", CAMERA_ANGLE, CAMERA_PITCH, CAMERA_ZOOM)
        body += struct.pack("<i", CURSOR_NONE)
        body += struct.pack("<ii", 0, 0)
    return bytes(head + body), captures


def read_version(template):
    """Version fields of a recorded replay (only debug builds compare them)."""
    if not template:
        return {"string": "Version 1.04", "time": "", "number": 65540, "exeCRC": 0, "iniCRC": 0}
    d = open(template, "rb").read()
    p = 6 + 12 + 2 + 8

    def wstr(p):
        e = p
        while d[e:e + 2] != b"\0\0":
            e += 2
        return d[p:e].decode("utf-16-le"), e + 2
    _, p = wstr(p)
    p += 16
    string, p = wstr(p)
    time, p = wstr(p)
    number, exe_crc, ini_crc = struct.unpack_from("<III", d, p)
    return {"string": string, "time": time, "number": number, "exeCRC": exe_crc, "iniCRC": ini_crc}


def slug(entry):
    return os.path.basename(os.path.dirname(entry["path"])).replace(" ", "-")


def select(maps, wanted):
    if not wanted:
        return maps
    names = {w.strip().lower() for w in wanted.split(",")}
    chosen = [m for m in maps if os.path.basename(os.path.dirname(m["path"])) in names or slug(m) in names]
    missing = names - {os.path.basename(os.path.dirname(m["path"])) for m in chosen} - {slug(m) for m in chosen}
    if missing:
        raise SystemExit(f"Karten nicht gefunden: {', '.join(sorted(missing))}")
    return chosen


# ---------------------------------------------------------------------------------------------
# Commands

def cmd_make(args):
    archives = args.archives or (CAMPAIGN_ARCHIVES if args.campaign else "MapsZH.big")
    maps = select(find_maps(args.game_dir, archives.split(","), args.campaign), args.maps)
    out_dir = os.path.join(args.user_dir, "Replays", replay_subdir(args))
    os.makedirs(out_dir, exist_ok=True)
    version = read_version(args.template)
    manifest = {"created": datetime.date.today().isoformat(), "maps": {}}
    for entry in maps:
        path, off, size = entry["file"]
        try:
            sides = map_sides(read_entry(path, off, size))
        except ValueError as error:
            print(f"{slug(entry)}: uebersprungen ({error})")
            continue
        observer = 1 + kept_map_players(sides)  # after neutral and the map players comes slot 0
        data, captures = build_replay(entry, observer, version)
        name = slug(entry)
        with open(os.path.join(out_dir, name + ".rep"), "wb") as f:
            f.write(data)
        manifest["maps"][name] = {"map": entry["path"], "observer": observer, "frames": captures}
        print(f"{name}: {len(captures)} Bilder, Beobachter (Slot 0) = Spieler {observer}")
    with open(os.path.join(out_dir, MANIFEST), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
    print(f"{len(manifest['maps'])} Replays in {out_dir}")


def replay_subdir(args):
    return CAMPAIGN_SUBDIR if args.campaign else REPLAY_SUBDIR


def load_manifest(user_dir, subdir):
    path = os.path.join(user_dir, "Replays", subdir, MANIFEST)
    if not os.path.isfile(path):
        raise SystemExit(f"{path} fehlt, zuerst 'make' ausfuehren")
    with open(path, encoding="utf-8") as f:
        return json.load(f)["maps"]


def cmd_capture(args):
    maps = load_manifest(args.user_dir, replay_subdir(args))
    wanted = {w.strip().lower().replace(" ", "-") for w in args.maps.split(",")} if args.maps else None
    exe = os.path.join(args.game_dir, args.exe)
    failed = 0
    for name, info in maps.items():
        if wanted and name not in wanted:
            continue
        out = os.path.join(args.out, name)
        os.makedirs(out, exist_ok=True)
        for old in os.listdir(out):
            if old.startswith("frame_") and old.endswith(".bmp"):
                os.remove(os.path.join(out, old))
        command = [exe, "-win", "-xres", str(args.width), "-yres", str(args.height), "-mute",
                   "-noFPSLimit", "-replay", f"{replay_subdir(args)}\\{name}.rep",
                   "-captureFrames", ",".join(map(str, info["frames"])), "-captureDir", out]
        try:
            code = subprocess.run(command, cwd=args.game_dir, timeout=args.timeout).returncode
        except subprocess.TimeoutExpired:
            code = "Zeitlimit"
        found = sum(1 for f in info["frames"] if os.path.isfile(os.path.join(out, f"frame_{f:06d}.bmp")))
        ok = found == len(info["frames"])
        failed += 0 if ok else 1
        print(f"{name}: {found}/{len(info['frames'])} Bilder, Exit {code}" + ("" if ok else "  <-- FEHLT"))
    sys.exit(failed)


def cmd_compare(args):
    failed = 0
    total = 0
    differing = set()
    for name in sorted(os.listdir(args.a)):
        dir_a, dir_b = os.path.join(args.a, name), os.path.join(args.b, name)
        if not os.path.isdir(dir_a):
            continue
        for frame in sorted(f for f in os.listdir(dir_a) if f.endswith(".bmp")):
            total += 1
            file_b = os.path.join(dir_b, frame)
            if not os.path.isfile(file_b):
                print(f"{name} {frame}: Bild fehlt in B")
                failed += 1
                differing.add(name)
                continue
            diff_dir = os.path.join(args.a, "..", "diff", name)
            os.makedirs(diff_dir, exist_ok=True)
            r = subprocess.run([args.imagediff, os.path.join(dir_a, frame), file_b,
                                "--out", os.path.join(diff_dir, frame), "--tolerance", str(args.tolerance),
                                # imagediff lets 0.5 % of the pixels differ unless told otherwise
                                "--max-bad-percent", str(args.max_bad_percent)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                failed += 1
                differing.add(name)
                print(f"{name} {frame}: {' | '.join((r.stdout + r.stderr).strip().splitlines())}")
    print(f"{total} Bilder verglichen, {failed} verschieden oder fehlend")
    if differing:
        # A first start of a new exe can differ once (smoke particles): capture these maps again
        # with both exes and compare again; only a repeated difference counts.
        print(f"Nochmal aufnehmen: --maps \"{','.join(sorted(differing))}\"")
    sys.exit(failed)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("make", help="Replays erzeugen")
    p.add_argument("--game-dir", required=True)
    p.add_argument("--archives", help="Archive mit MapCache.ini und Karten (Komma-Liste), Vorgabe MapsZH.big, "
                   f"mit --campaign {CAMPAIGN_ARCHIVES}")
    p.add_argument("--campaign", action="store_true", help="Kampagnen- und andere Einzelspielerkarten statt Mehrspielerkarten")
    p.add_argument("--maps", help="nur diese Karten (Ordnername, Komma-Liste)")
    p.add_argument("--template", help="aufgenommenes Replay, dessen Versionsfelder uebernommen werden")
    p.add_argument("--user-dir", default=user_data_dir())
    p.set_defaults(func=cmd_make)

    p = sub.add_parser("capture", help="Bilder mit einer exe aufnehmen")
    p.add_argument("--game-dir", required=True)
    p.add_argument("--exe", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--maps")
    p.add_argument("--campaign", action="store_true", help="die Replays von make --campaign")
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--height", type=int, default=720)
    p.add_argument("--timeout", type=int, default=600, help="Sekunden je Karte")
    p.add_argument("--user-dir", default=user_data_dir())
    p.set_defaults(func=cmd_capture)

    p = sub.add_parser("compare", help="zwei Aufnahme-Ordner vergleichen")
    p.add_argument("--a", required=True)
    p.add_argument("--b", required=True)
    p.add_argument("--imagediff", required=True)
    p.add_argument("--tolerance", type=int, default=0, help="erlaubte Abweichung je Farbkanal")
    p.add_argument("--max-bad-percent", type=float, default=0.0, help="erlaubter Anteil abweichender Pixel")
    p.set_defaults(func=cmd_compare)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
