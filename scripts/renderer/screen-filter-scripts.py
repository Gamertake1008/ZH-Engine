"""Finds the maps whose scripts switch on a screen filter (black and white, motion blur) or a fade.

Why: the Direct3D 11 port moved the screen filters of W3DShaderManager (black and white,
motion blur zoom, cross fade) to the renderer. They were only checked with a forced test
patch (Werkzeuge/filter-test.patch), never in a real game. In a release build only map
scripts switch them on (the demo keys in CommandXlat.cpp exist only in RTS_DEBUG builds),
so this script reads every shipped map and script file and lists the scripts that use
these actions:
  CAMERA_BW_MODE_BEGIN / _END             black and white filter (FT_VIEW_BW_FILTER)
  CAMERA_MOTION_BLUR, _JUMP, _FOLLOW,
  CAMERA_MOTION_BLUR_END_FOLLOW           motion blur filter (FT_VIEW_MOTION_BLUR_FILTER)
  CAMERA_FADE_ADD/SUBTRACT/SATURATE/MULTIPLY
                                          fades of the script engine (no shader filter,
                                          listed because they are also screen effects)
The cross fade filter (FT_VIEW_CROSSFADE) has no script action; only a debug key uses it.

File format (GeneralsMD/Code/GameEngine/Source/Common/System/DataChunk.cpp):
  optional compression header "EAR\\0" (RefPack) or "ZL1\\0".."ZL9\\0" (zlib) + uncompressed
  size, then the packed data (Core/Libraries/Source/Compression/CompressionManager.cpp)
  "CkMp", symbol count, per symbol: length byte, name, id (u32)
  chunks: id (u32), version (u16), data size (i32), data (may contain sub chunks)
  ScriptAction / ScriptActionFalse data: action type (i32), version 2 adds the internal
  name as name key (i32, symbol id << 8). Script data starts with the script name.
The action is identified by its internal name where present (version 2), as the game does.

Usage:
  python screen-filter-scripts.py --game-dir D:\\ZH-Engine-Test [--out report.txt]
Read only: nothing in the game folder is changed.
"""

import argparse
import collections
import os
import struct
import zlib

ACTIONS = {
    "CAMERA_BW_MODE_BEGIN": "Schwarz-Weiss an",
    "CAMERA_BW_MODE_END": "Schwarz-Weiss aus",
    "CAMERA_MOTION_BLUR": "Zoom-Unschaerfe",
    "CAMERA_MOTION_BLUR_JUMP": "Zoom-Unschaerfe mit Sprung",
    "CAMERA_MOTION_BLUR_FOLLOW": "Bewegungsunschaerfe beim Folgen an",
    "CAMERA_MOTION_BLUR_END_FOLLOW": "Bewegungsunschaerfe beim Folgen aus",
    "CAMERA_FADE_ADD": "Ueberblenden (addieren)",
    "CAMERA_FADE_SUBTRACT": "Ueberblenden (abziehen)",
    "CAMERA_FADE_SATURATE": "Ueberblenden (saettigen)",
    "CAMERA_FADE_MULTIPLY": "Ueberblenden (multiplizieren)",
}

# Version 1 actions (the Generals maps) carry only the number from enum ScriptActionType.
# For these actions it is the same in Generals and Zero Hour (Scripts.h of both, counted
# 2026-12-07): 121 CAMERA_FADE_ADD ... 136 CAMERA_MOTION_BLUR_END_FOLLOW.
VERSION1_TYPES = {
    121: "CAMERA_FADE_ADD", 122: "CAMERA_FADE_SUBTRACT", 123: "CAMERA_FADE_SATURATE",
    124: "CAMERA_FADE_MULTIPLY", 125: "CAMERA_BW_MODE_BEGIN", 126: "CAMERA_BW_MODE_END",
    133: "CAMERA_MOTION_BLUR", 134: "CAMERA_MOTION_BLUR_JUMP", 135: "CAMERA_MOTION_BLUR_FOLLOW",
    136: "CAMERA_MOTION_BLUR_END_FOLLOW",
}

ARCHIVES = ["MapsZH.big", "INIZH.big", "PatchZH.big",
            os.path.join("ZH_Generals", "maps.big"), os.path.join("ZH_Generals", "INI.big"),
            os.path.join("ZH_Generals", "Patch.big")]
SUFFIXES = (".map", ".scb")


def big_files(path):
    """Yields (name, bytes) of the map and script files in a BIG archive."""
    with open(path, "rb") as f:
        head = f.read(16)
        if head[:4] not in (b"BIGF", b"BIG4"):
            raise SystemExit(f"kein BIG-Archiv: {path}")
        count, = struct.unpack(">I", head[8:12])
        entries = []
        for _ in range(count):
            off, size = struct.unpack(">II", f.read(8))
            name = bytearray()
            while (c := f.read(1)) != b"\0":
                name += c
            entries.append((name.decode("latin-1"), off, size))
        for name, off, size in entries:
            if name.lower().endswith(SUFFIXES):
                f.seek(off)
                yield name, f.read(size)


def refpack(src):
    """Decodes RefPack data (the format behind the "EAR" header)."""
    flags = (src[0] << 8) | src[1]
    p = 2
    width = 4 if flags & 0x8000 else 3
    if flags & 0x0100:
        p += width
    size = int.from_bytes(src[p:p + width], "big")
    p += width
    out = bytearray()
    while True:
        b0 = src[p]
        if b0 < 0x80:
            b1 = src[p + 1]; p += 2
            lit, length, off = b0 & 3, ((b0 & 0x1C) >> 2) + 3, ((b0 & 0x60) << 3) + b1 + 1
        elif b0 < 0xC0:
            b1, b2 = src[p + 1], src[p + 2]; p += 3
            lit, length, off = b1 >> 6, (b0 & 0x3F) + 4, ((b1 & 0x3F) << 8) + b2 + 1
        elif b0 < 0xE0:
            b1, b2, b3 = src[p + 1], src[p + 2], src[p + 3]; p += 4
            lit, length = b0 & 3, ((b0 & 0x0C) << 6) + b3 + 5
            off = ((b0 & 0x10) << 12) + (b1 << 8) + b2 + 1
        elif b0 < 0xFC:
            p += 1
            lit = ((b0 & 0x1F) << 2) + 4
            out += src[p:p + lit]; p += lit
            continue
        else:
            p += 1
            lit = b0 & 3
            out += src[p:p + lit]
            break
        out += src[p:p + lit]; p += lit
        for _ in range(length):
            out.append(out[-off])
    if len(out) != size:
        raise ValueError(f"RefPack: {len(out)} statt {size} Bytes")
    return bytes(out)


def unpack(data):
    if data[:4] == b"EAR\0":
        return refpack(data[8:])
    if data[:2] == b"ZL" and data[3:4] == b"\0":
        return zlib.decompress(data[8:])
    return data


def read_toc(data):
    if data[:4] != b"CkMp":
        return None, 0
    count, = struct.unpack_from("<i", data, 4)
    p, names = 8, {}
    for _ in range(count):
        n = data[p]
        name = data[p + 1:p + 1 + n].decode("latin-1")
        sid, = struct.unpack_from("<I", data, p + 1 + n)
        names[sid] = name
        p += 1 + n + 4
    return names, p


def ascii_string(data, p):
    n, = struct.unpack_from("<H", data, p)
    if p + 2 + n > len(data):
        raise ValueError("Text laenger als die Datei")
    return data[p + 2:p + 2 + n].decode("latin-1"), p + 2 + n


def plausible_name(text):
    """Script and group names are short printable text; a false chunk match is not."""
    return 0 < len(text) <= 200 and all(32 <= ord(c) < 127 or ord(c) >= 160 for c in text)


def action_parameters(data, r, end):
    """Reads the parameters of an action. Returns None if they do not fill the chunk exactly."""
    nparm, = struct.unpack_from("<i", data, r)
    r += 4
    if not 0 <= nparm <= 12:
        return None
    parms = []
    for _ in range(nparm):
        ptype, = struct.unpack_from("<i", data, r)
        r += 4
        if not 0 <= ptype <= 100:
            return None
        if ptype == 16:  # COORD3D
            parms.append(tuple(round(v, 1) for v in struct.unpack_from("<fff", data, r)))
            r += 12
        else:
            iv, rv = struct.unpack_from("<if", data, r)
            r += 8
            sv, r = ascii_string(data, r)
            parms.append(sv if sv else (round(rv, 3) if ptype == 1 else iv))
    return parms if r == end else None


def scripts_of(data):
    """Returns [(script group, script name, active, action name, parameter ints)]."""
    names, p = read_toc(data)
    if names is None:
        return None
    ids = {v: k for k, v in names.items()}
    by_id = names
    wanted = {ids[n] for n in ("ScriptAction", "ScriptActionFalse") if n in ids}
    script_id, group_id = ids.get("Script"), ids.get("ScriptGroup")
    if not wanted:
        return []
    # Scan for chunk headers. Scripts and groups are remembered with their extent, so
    # each action can be given to the innermost script around it.
    found, scripts, groups = [], [], []
    for q in range(p, len(data) - 10):
        cid, = struct.unpack_from("<I", data, q)
        if cid not in wanted and cid != script_id and cid != group_id:
            continue
        ver, size = struct.unpack_from("<Hi", data, q + 4)
        if not (1 <= ver <= 9) or size < 4 or q + 10 + size > len(data):
            continue
        body = q + 10
        try:
            if cid == script_id:
                # Script: name, comment, condition comment, action comment, then isActive.
                name, r = ascii_string(data, body)
                for _ in range(3):
                    _, r = ascii_string(data, r)
                if plausible_name(name) and r < body + size:
                    scripts.append((body, body + size, name, data[r] != 0))
            elif cid == group_id:
                name, r = ascii_string(data, body)
                if plausible_name(name):
                    groups.append((body, body + size, name))
            else:
                atype, = struct.unpack_from("<i", data, body)
                action = VERSION1_TYPES.get(atype, f"Typ {atype}")
                if ver >= 2:
                    key, = struct.unpack_from("<i", data, body + 4)
                    action = by_id.get(key >> 8, action)
                if action in ACTIONS:
                    parms = action_parameters(data, body + (8 if ver >= 2 else 4), body + size)
                    if parms is not None:
                        found.append((q, action, parms, by_id.get(cid)))
        except (struct.error, ValueError):
            pass
    result = []
    for q, action, parms, kind in found:
        sc = [s for s in scripts if s[0] <= q < s[1]]
        gr = [g for g in groups if g[0] <= q < g[1]]
        script = max(sc, key=lambda s: s[0]) if sc else (0, 0, "?", True)
        group = max(gr, key=lambda g: g[0])[2] if gr else ""
        result.append((group, script[2], script[3], action, parms, kind == "ScriptActionFalse"))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--game-dir", required=True)
    parser.add_argument("--out", help="Bericht zusaetzlich in diese Datei schreiben")
    args = parser.parse_args()

    lines, seen, totals = [], set(), collections.Counter()
    read = 0
    for archive in ARCHIVES:
        path = os.path.join(args.game_dir, archive)
        if not os.path.exists(path):
            continue
        for name, raw in big_files(path):
            key = name.lower().replace("/", "\\")
            if key in seen:
                continue
            seen.add(key)
            read += 1
            try:
                hits = scripts_of(unpack(raw))
            except (ValueError, IndexError, struct.error) as e:
                lines.append(f"FEHLER {archive} :: {name}: {e}")
                continue
            if hits is None:
                lines.append(f"kein Chunk-Format: {archive} :: {name}")
                continue
            if not hits:
                continue
            lines.append(f"\n{name}  [{archive}]")
            for group, script, active, action, parms, false_branch in hits:
                totals[action] += 1
                state = "" if active else "  (Skript abgeschaltet)"
                branch = "  (Sonst-Zweig)" if false_branch else ""
                where = f"{group} / {script}" if group else script
                lines.append(f"   {ACTIONS[action]:36} {action:30} Skript: {where}  Parameter: {parms}{state}{branch}")
    head = [f"{read} Karten- und Skriptdateien gelesen.", "", "Aktion | Anzahl"]
    head += [f"{a} | {totals[a]}" for a in ACTIONS]
    report = "\n".join(head + lines)
    print(report)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report + "\n")


if __name__ == "__main__":
    main()
