"""Finds what switches on the five effects of the renderer port step 5 in the shipped data.

Why: W3DSmudge, W3DWaterTracks, W3DTreeBuffer, W3DTerrainParticles and W3DSnow are moved to
the renderer one file at a time, each checked pixel for pixel against a replay. That needs
a replay in which the effect is on screen. This script reads the INI files and the maps of
the game (read only) and lists for each effect what triggers it:

  W3DSmudge            particle systems of type SMUDGE (ParticleSystem.ini "Type = SMUDGE";
                       the game also treats a template whose ParticleName starts with "SMUDGE." as one,
                       see ParticleSystemInfo::validate) and the objects and FX that use them
  W3DTerrainParticles  particle systems with "IsGroundAligned = Conforming"
                       (only drawn when ENABLE_TERRAIN_CONFORMING_PARTICLES is on)
  W3DTreeBuffer        objects with "Draw = W3DTreeDraw"; which maps place them
  W3DWaterTracks       maps that come with a .wak file (waves on the shore,
                       WaterTracksRenderSystem::loadTracks)
  W3DSnow              "SnowEnabled = Yes" in a Weather block (Weather.ini or a map's map.ini)

Usage:
  python effect-triggers.py --game-dir D:\\ZH-Engine-Test [--out report.txt]
Nothing in the game folder is changed.
"""

import argparse
import collections
import os
import re
import struct
import zlib

INI_ARCHIVES = ["INIZH.big", "PatchZH.big", os.path.join("ZH_Generals", "INI.big")]
MAP_ARCHIVES = ["MapsZH.big", "PatchZH.big", os.path.join("ZH_Generals", "maps.big")]


def big_entries(path):
    """Returns [(name, offset, size)] of a BIG archive."""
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
    return entries


def read_entry(path, off, size):
    with open(path, "rb") as f:
        f.seek(off)
        return f.read(size)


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


def files_of(game_dir, archives, suffixes):
    """Yields (archive, name, bytes) once per file name; the first archive in the list wins,
    as loose files and newer archives win in the game (closest we get without the full
    load order)."""
    seen = set()
    for archive in archives:
        path = os.path.join(game_dir, archive)
        if not os.path.exists(path):
            continue
        for name, off, size in big_entries(path):
            key = name.lower().replace("/", "\\")
            if not key.endswith(suffixes) or key in seen:
                continue
            seen.add(key)
            yield archive, name, read_entry(path, off, size)


def strip_comment(line):
    for mark in (";", "//"):
        i = line.find(mark)
        if i >= 0:
            line = line[:i]
    return line.strip()


def ini_blocks(text):
    """Yields (block type, block name, [lines]) of the top level blocks of an INI text.
    The shipped INI files write a top level block at the start of the line ("Object Name",
    "ParticleSystem Name", "Weather") and everything inside it indented, so a line that is
    not indented, has no '=' and is not "End" starts the next block. Nested blocks
    (modules, condition states) stay inside the lines of their top level block."""
    block = None
    for raw in text.splitlines():
        line = strip_comment(raw)
        if not line:
            continue
        words = line.split()
        indented = raw[:1] in (" ", "\t")
        if not indented and "=" not in line and words[0].lower() != "end":
            if block is not None:
                yield block
            block = (words[0], words[1] if len(words) > 1 else "", [])
            continue
        if block is not None:
            block[2].append(line)
    if block is not None:
        yield block


def field(lines, name):
    """Value of the first 'name = value' line, lower case, or None."""
    for line in lines:
        m = re.match(r"^" + re.escape(name) + r"\s*=\s*(.*)$", line, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return None


def scan_ini(game_dir):
    smudge, conforming, trees, snow, users = [], [], {}, [], collections.defaultdict(set)
    texts = {}
    for archive, name, raw in files_of(game_dir, INI_ARCHIVES, (".ini",)):
        texts[(archive, name)] = raw.decode("latin-1")
    for (archive, name), text in texts.items():
        for btype, bname, lines in ini_blocks(text):
            kind = btype.lower()
            if kind == "particlesystem":
                ptype = (field(lines, "Type") or "").upper()
                pname = field(lines, "ParticleName") or ""
                if ptype == "SMUDGE" or pname.upper().startswith("SMUDGE."):
                    smudge.append((bname, f"Type = {ptype or '-'}, ParticleName = {pname}", name))
                if (field(lines, "IsGroundAligned") or "").lower() == "conforming":
                    conforming.append((bname, name))
            elif kind in ("object", "objectreskin"):
                for line in lines:
                    if re.match(r"^Draw\s*=\s*W3DTreeDraw\b", line, re.IGNORECASE):
                        topple = any(re.match(r"^DoTopple\s*=\s*yes\b", l, re.IGNORECASE) for l in lines)
                        trees[bname] = (name, topple)
            elif kind == "weather":
                value = field(lines, "SnowEnabled")
                if value is not None:
                    snow.append((name, value))
    # Who uses the smudge and conforming particle systems (FX lists, objects, weapons).
    wanted = {s[0] for s in smudge} | {c[0] for c in conforming}
    if wanted:
        pattern = re.compile(r"(?<![\w.])(" + "|".join(re.escape(w) for w in sorted(wanted)) + r")(?![\w.])",
                             re.IGNORECASE)
        for (archive, name), text in texts.items():
            for btype, bname, lines in ini_blocks(text):
                if btype.lower() == "particlesystem":
                    continue
                for line in lines:
                    for m in pattern.finditer(line):
                        users[m.group(1).upper()].add(f"{btype} {bname} ({name})")
    return smudge, conforming, trees, snow, users


def scan_maps(game_dir, tree_names):
    """Returns {map folder: {"wak": bool, "snow": value or None, "trees": Counter}}."""
    maps = collections.defaultdict(lambda: {"wak": False, "snow": None, "trees": collections.Counter(), "map": None})
    tree_patterns = {t: struct.pack("<H", len(t)) + t.encode("latin-1") for t in tree_names}
    for archive, name, raw in files_of(game_dir, MAP_ARCHIVES, (".map", ".wak", ".ini")):
        key = name.replace("/", "\\")
        folder = os.path.dirname(key)
        low = key.lower()
        if not low.startswith("maps\\"):
            continue
        entry = maps[folder]
        if low.endswith(".wak"):
            entry["wak"] = True
        elif low.endswith("map.ini"):
            for btype, bname, lines in ini_blocks(raw.decode("latin-1")):
                if btype.lower() == "weather":
                    entry["snow"] = field(lines, "SnowEnabled")
        elif low.endswith(".map"):
            entry["map"] = f"{name} [{archive}]"
            try:
                data = unpack(raw)
            except (ValueError, IndexError) as e:
                entry["map"] += f" (FEHLER {e})"
                continue
            for tree, pat in tree_patterns.items():
                n = data.count(pat)
                if n:
                    entry["trees"][tree] = n
    return maps


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--game-dir", required=True)
    parser.add_argument("--out", help="Bericht zusaetzlich in diese Datei schreiben")
    args = parser.parse_args()

    smudge, conforming, trees, snow, users = scan_ini(args.game_dir)
    maps = scan_maps(args.game_dir, trees.keys())
    out = []
    out.append("== W3DSmudge: Partikelsysteme vom Typ SMUDGE")
    for bname, ptype, file in sorted(smudge):
        out.append(f"   {bname}  ({ptype}, {file})")
        for user in sorted(users.get(bname.upper(), ())):
            out.append(f"      benutzt von {user}")
    out.append(f"   Anzahl: {len(smudge)}")
    out.append("")
    out.append("== W3DTerrainParticles: Partikelsysteme mit IsGroundAligned = Conforming")
    for bname, file in sorted(conforming):
        out.append(f"   {bname}  ({file})")
        for user in sorted(users.get(bname.upper(), ())):
            out.append(f"      benutzt von {user}")
    out.append(f"   Anzahl: {len(conforming)}")
    out.append("")
    out.append("== W3DSnow: Weather-Bloecke mit SnowEnabled")
    for file, value in snow:
        out.append(f"   {file}: SnowEnabled = {value}")
    snow_maps = sorted(f for f, e in maps.items() if e["snow"] is not None)
    for folder in snow_maps:
        out.append(f"   {folder}\\map.ini: SnowEnabled = {maps[folder]['snow']}")
    out.append("")
    out.append("== W3DTreeBuffer: Objekte mit Draw = W3DTreeDraw")
    for tree, (file, topple) in sorted(trees.items()):
        out.append(f"   {tree}  ({file}){'  DoTopple = Yes (kippt um)' if topple else ''}")
    out.append(f"   Anzahl: {len(trees)}")
    out.append("")
    out.append("== Karten (W3DWaterTracks: .wak; W3DTreeBuffer: Baeume auf der Karte; W3DSnow: map.ini)")
    with_map = sorted(f for f, e in maps.items() if e["map"])
    for folder in with_map:
        e = maps[folder]
        trees_on_map = sum(e["trees"].values())
        out.append(f"   {os.path.basename(folder):40} wak={'ja ' if e['wak'] else 'nein'} "
                   f"baeume={trees_on_map:5} schnee={e['snow'] or '-'}")
    out.append(f"   Karten: {len(with_map)}, mit .wak: {sum(1 for f in with_map if maps[f]['wak'])}, "
               f"mit Baeumen: {sum(1 for f in with_map if maps[f]['trees'])}, "
               f"mit eigenem SnowEnabled: {sum(1 for f in with_map if maps[f]['snow'] is not None)}")
    report = "\n".join(out)
    print(report)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report + "\n")


if __name__ == "__main__":
    main()
