"""Finds the models (and the game objects using them) that need the rare texture mappers.

Why: the Direct3D 11 port moved every texture mapper (texture coordinate generator) of the
W3D vertex materials to neutral renderer terms. The measuring replays only ever draw the
LinearOffset and Environment mappers, so the others were never checked in a picture
(Plan/DirectX11, "Bekannte Pruefluecken"). To check them, a replay must show models that
use them. This script lists those models and the INI objects that draw them.

Where the mappers come from
  - W3D files: every vertex material (chunk W3D_CHUNK_VERTEX_MATERIAL) has an Attributes
    field with one mapping byte per texture stage (W3DVERTMAT_STAGE0/1_MAPPING_*, w3d_file.h)
    and optional argument text (W3D_CHUNK_VERTEX_MAPPER_ARGS0/1, e.g. "UPerSec=0.5").
    VertexMaterialClass::Parse_Mapping_Args turns them into mapper objects.
  - Code: MatrixMapperClass is created only by projector.cpp and texproject.cpp (projected
    textures and shadows). CompositeMapperClass is never created. Neither can be found in
    the model files; the script only lists the W3D mappers.

Model archives are read in the order the game would prefer them: Zero Hour archives
first (W3DZH.big), then the Generals base archives (ZH_Generals\\W3D.big). Same for INI
files (INIZH.big, then ZH_Generals\\INI.big). A file name found in an earlier archive hides
the same name in a later one.

Usage:
  python texture-mappers.py --game-dir D:\\ZH-Engine-Test [--all] [--out report.txt]

--all also lists models with the common mappers (Environment, LinearOffset, ...).
Read only: nothing in the game folder is changed.
"""

import argparse
import collections
import os
import re
import struct
import sys

MAPPING = {
    0x00: "UV", 0x01: "Environment", 0x02: "CheapEnvironment", 0x03: "Screen",
    0x04: "LinearOffset", 0x05: "Silhouette", 0x06: "Scale", 0x07: "Grid", 0x08: "Rotate",
    0x09: "SineLinearOffset", 0x0A: "StepLinearOffset", 0x0B: "ZigZagLinearOffset",
    0x0C: "WSClassicEnvironment", 0x0D: "WSEnvironment", 0x0E: "GridClassicEnvironment",
    0x0F: "GridEnvironment", 0x10: "Random", 0x11: "Edge", 0x12: "BumpEnv",
    0x13: "GridWSClassicEnvironment", 0x14: "GridWSEnvironment",
}
# Already seen in the measuring replays (Plan/DirectX11), or plain texture coordinates.
COMMON = {"UV", "Environment", "LinearOffset"}

W3D_CHUNK_MESH = 0x00000000
W3D_CHUNK_MESH_HEADER3 = 0x0000001F
W3D_CHUNK_VERTEX_MATERIALS = 0x0000002A
W3D_CHUNK_VERTEX_MATERIAL = 0x0000002B
W3D_CHUNK_VERTEX_MATERIAL_NAME = 0x0000002C
W3D_CHUNK_VERTEX_MATERIAL_INFO = 0x0000002D
W3D_CHUNK_VERTEX_MAPPER_ARGS0 = 0x0000002E
W3D_CHUNK_VERTEX_MAPPER_ARGS1 = 0x0000002F

MODEL_ARCHIVES = ["W3DZH.big", os.path.join("ZH_Generals", "W3D.big")]
INI_ARCHIVES = ["INIZH.big", os.path.join("ZH_Generals", "INI.big")]


def big_files(path, suffix):
    """Yields (name, bytes) of the files in a BIG archive whose name ends with suffix."""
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
            if name.lower().endswith(suffix):
                f.seek(off)
                yield name, f.read(size)


def chunks(data, start, end):
    """Yields (id, payload start, payload end, has sub chunks) of the chunks in data[start:end]."""
    p = start
    while p + 8 <= end:
        cid, size = struct.unpack_from("<II", data, p)
        length = size & 0x7FFFFFFF
        yield cid, p + 8, p + 8 + length, bool(size & 0x80000000)
        p += 8 + length


def cstring(raw):
    return raw.split(b"\0", 1)[0].decode("latin-1")


def vertex_materials(data, start, end):
    """Yields (material name, attributes, args0, args1) of a W3D_CHUNK_VERTEX_MATERIALS chunk."""
    for cid, s, e, _ in chunks(data, start, end):
        if cid != W3D_CHUNK_VERTEX_MATERIAL:
            continue
        name, attributes, args = "", 0, ["", ""]
        for sub, ss, se, _ in chunks(data, s, e):
            if sub == W3D_CHUNK_VERTEX_MATERIAL_NAME:
                name = cstring(data[ss:se])
            elif sub == W3D_CHUNK_VERTEX_MATERIAL_INFO:
                attributes, = struct.unpack_from("<I", data, ss)
            elif sub == W3D_CHUNK_VERTEX_MAPPER_ARGS0:
                args[0] = cstring(data[ss:se])
            elif sub == W3D_CHUNK_VERTEX_MAPPER_ARGS1:
                args[1] = cstring(data[ss:se])
        yield name, attributes, args[0], args[1]


def model_mappers(data):
    """Returns [(mesh, material, stage, mapper, args)] of one W3D file."""
    found = []
    for cid, s, e, _ in chunks(data, 0, len(data)):
        if cid != W3D_CHUNK_MESH:
            continue
        mesh = "?"
        for sub, ss, se, _ in chunks(data, s, e):
            if sub == W3D_CHUNK_MESH_HEADER3:
                # W3dMeshHeader3Struct: Version, Attributes, MeshName[16], ContainerName[16]
                mesh = cstring(data[ss + 8:ss + 24])
            elif sub == W3D_CHUNK_VERTEX_MATERIALS:
                for name, attributes, args0, args1 in vertex_materials(data, ss, se):
                    for stage, shift, args in ((0, 16, args0), (1, 8, args1)):
                        code = (attributes >> shift) & 0xFF
                        mapper = MAPPING.get(code, f"unbekannt 0x{code:02X}")
                        if mapper != "UV":
                            found.append((mesh, name, stage, mapper, " ".join(args.split())))
    return found


def load_models(game_dir):
    seen = set()
    models = {}
    for archive in MODEL_ARCHIVES:
        path = os.path.join(game_dir, archive)
        for name, data in big_files(path, ".w3d"):
            key = os.path.splitext(os.path.basename(name))[0].upper()
            if key in seen:
                continue
            seen.add(key)
            try:
                result = model_mappers(data)
            except struct.error as e:
                print(f"FEHLER {archive} :: {name}: {e}", file=sys.stderr)
                continue
            if result:
                models[key] = (archive, result)
    return models, len(seen)


def load_inis(game_dir):
    seen = {}
    for archive in INI_ARCHIVES:
        path = os.path.join(game_dir, archive)
        for name, data in big_files(path, ".ini"):
            key = name.lower().replace("/", "\\")
            if key not in seen:
                seen[key] = data.decode("latin-1")
    return seen


def model_users(inis, wanted):
    """Returns {model: {(ini file, top level block)}} for the wanted model names."""
    users = collections.defaultdict(set)
    token = re.compile(r"[A-Za-z0-9_]+")
    for name, text in inis.items():
        block = ""
        for line in text.splitlines():
            code = line.split(";", 1)[0].split("//", 1)[0]
            if not code.strip():
                continue
            if not code[0].isspace() and code.strip().lower() != "end":
                block = " ".join(code.split()[:2])
            for word in token.findall(code):
                upper = word.upper()
                if upper in wanted:
                    users[upper].add((name, block))
    return users


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--game-dir", required=True)
    parser.add_argument("--all", action="store_true", help="auch die haeufigen Mapper auflisten")
    parser.add_argument("--out", help="Bericht zusaetzlich in diese Datei schreiben")
    args = parser.parse_args()

    models, total = load_models(args.game_dir)
    inis = load_inis(args.game_dir)

    by_mapper = collections.defaultdict(list)
    for model, (archive, entries) in models.items():
        for mesh, material, stage, mapper, margs in entries:
            by_mapper[mapper].append((model, archive, mesh, material, stage, margs))
    rare = {m for m in by_mapper if m not in COMMON}
    shown = sorted(by_mapper) if args.all else sorted(rare)
    users = model_users(inis, {e[0] for m in shown for e in by_mapper[m]})

    lines = [f"{total} Modelle gelesen, {len(inis)} INI-Dateien.", "",
             "Mapper | Modelle | Materialien"]
    for mapper in sorted(by_mapper, key=lambda m: (m in COMMON, m)):
        entries = by_mapper[mapper]
        lines.append(f"{mapper} | {len({e[0] for e in entries})} | {len(entries)}")
    for mapper in shown:
        lines += ["", f"== {mapper}"]
        for model in sorted({e[0] for e in by_mapper[mapper]}):
            entries = [e for e in by_mapper[mapper] if e[0] == model]
            lines.append(f"  {model} ({entries[0][1]})")
            for _, _, mesh, material, stage, margs in entries:
                lines.append(f"     Netz {mesh}, Material {material}, Stufe {stage}" + (f", Argumente: {margs}" if margs else ""))
            refs = sorted(users.get(model, ()))
            if not refs:
                lines.append("     in keiner INI-Datei genannt")
            for ini, block in refs:
                lines.append(f"     benutzt von: {block}  [{ini}]")
    report = "\n".join(lines)
    print(report)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report + "\n")


if __name__ == "__main__":
    main()
