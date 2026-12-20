# assemble-shaders.py
# Assembles the game's Direct3D 8 shader sources (.nvp = ps.1.x, .nvv = vs.1.1) into
# token arrays for materialtest (scene "shaders"), plus a few test shaders that
# exercise what the game's shaders do not (modifiers, ranges, co-issue).
# Supports the instruction set of ps.1.1-1.3 and vs.1.1 as far as the game and the
# tests need it.
#
#   python scripts/renderer/assemble-shaders.py              # writes Core/Tools/MaterialTest/GameShaders.h
#   python scripts/renderer/assemble-shaders.py --check DIR  # compares with extracted .pso/.vso files in DIR
#
# The generated header is committed; run the script again after changing a shader.
import os
import re
import struct
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
SHADER_DIRS = [
    os.path.join(ROOT, 'GeneralsMD', 'Code', 'GameEngineDevice', 'Source', 'W3DDevice', 'GameClient', 'Shaders'),
    os.path.join(ROOT, 'Generals', 'Code', 'GameEngineDevice', 'Source', 'W3DDevice', 'GameClient', 'Shaders'),
]
# the water shaders, written as token arrays in the water effect of the Direct3D 8 renderer
EFFECTS_FILE = os.path.join(ROOT, 'Core', 'Libraries', 'Source', 'WWVegas', 'WW3D2', 'Backend', 'DX8Effects.cpp')
# (array name, file) - Zero Hour's copy first (GeneralsMD), then Generals
GAME_SHADERS = [
    ('terrain_pso', 'terrain.nvp'), ('terrainnoise_pso', 'terrainnoise.nvp'), ('terrainnoise2_pso', 'terrainnoise2.nvp'),
    ('roadnoise2_pso', 'roadnoise2.nvp'), ('fterrain_pso', 'fterrain.nvp'), ('fterrain0_pso', 'fterrain0.nvp'),
    ('fterrainnoise_pso', 'fterrainnoise.nvp'), ('fterrainnoise2_pso', 'fterrainnoise2.nvp'),
    ('monochrome_pso', 'monochrome.nvp'), ('invmonochrome_pso', 'invmonochrome.nvp'), ('motionblur_pso', 'motionblur.nvp'),
    ('Trees_pso', 'Trees.nvp'),
    ('Trees_vso', 'Trees.nvv'), ('MotionBlur_vso', 'MotionBlur.nvv'),
]
# variants with preprocessor symbols (not in the shipped files): (array name, file, defines)
GAME_VARIANTS = []

# Test shaders (not from the game): what the game's shaders leave out.
TEST_SHADERS = {
    # values above 1 and below 0 between instructions: is the range clamped?
    'range_pso': '''ps.1.1
tex t0
tex t1
add r0, t0, t1          ; up to 2
mul r0, r0, c0          ; c0 = 0.5
sub r1, t0, t1          ; -1..1
add r1, r1, c1          ; c1 = 0.5
lrp r0.a, t0.a, r0.a, r1.a
''',
    'range4_pso': '''ps.1.1
tex t0
add_x4 r0, t0, t0       ; up to 8
mul r0, r0, c0          ; c0 = 0.125
''',
    'modifiers_pso': '''ps.1.1
tex t0
tex t1
mad r0, t0_bx2, t1_bias, c2
mul_x2 r1, 1-t0, -t1
add_d2 r1, r1, c1
lrp r0.rgb, t1.a, r0, r1
+mov r0.a, -r1.a
dp3_sat r1, t0_bx2, t1_bx2   ; ps.1.1: dp3 cannot write alpha alone
mad r0, r0, r1, c3
''',
    'cnd_pso': '''ps.1.1
def c3, 0.25, 0.5, 0.75, 1.0
tex t0
tex t1
mov r0.a, t0.a
cnd r1, r0.a, t0, t1
mul_sat r0.rgb, r1, c3
+add r0.a, t1.a, c3.a
''',
    'coissue_pso': '''ps.1.1
tex t0
tex t1
mov r0, t0
mul r0.rgb, r0, t1
+add r0.a, r0.a, t1.a
''',
    'texcoord_pso': '''ps.1.1
texcoord t0
tex t1
mad r0, t0, t1, v1
''',
}

OPCODES = {
    'nop': 0, 'mov': 1, 'add': 2, 'sub': 3, 'mad': 4, 'mul': 5, 'rcp': 6, 'rsq': 7, 'dp3': 8, 'dp4': 9, 'min': 10, 'max': 11,
    'slt': 12, 'sge': 13, 'exp': 14, 'log': 15, 'lit': 16, 'dst': 17, 'lrp': 18, 'frc': 19, 'm4x4': 20, 'm4x3': 21,
    'm3x4': 22, 'm3x3': 23, 'm3x2': 24, 'texcoord': 64, 'texkill': 65, 'tex': 66, 'texbem': 67, 'texbeml': 68,
    'texreg2ar': 69, 'texreg2gb': 70, 'expp': 78, 'logp': 79, 'cnd': 80, 'def': 81, 'cmp': 88,
}
COMP = {'x': 0, 'y': 1, 'z': 2, 'w': 3, 'r': 0, 'g': 1, 'b': 2, 'a': 3}


def preprocess(text, defines):
    """The part of the C preprocessor the shader files use: #define NAME value,
    #ifdef / #ifndef / #else / #endif. Also strips comments."""
    defines = dict(defines)
    lines, active = [], [True]
    for line in text.splitlines():
        line = line.split(';')[0].split('//')[0].strip()
        if not line:
            continue
        if line.startswith('#'):
            word, _, rest = line[1:].strip().partition(' ')
            rest = rest.strip()
            if word in ('ifdef', 'ifndef'):
                active.append(active[-1] and ((rest in defines) == (word == 'ifdef')))
            elif word == 'else':
                active[-1] = not active[-1] and active[-2]
            elif word == 'endif':
                active.pop()
            elif word == 'define' and active[-1]:
                name, _, value = rest.partition(' ')
                defines[name] = value.strip()
            continue
        if not active[-1]:
            continue
        for name, value in defines.items():
            line = re.sub(r'\b' + re.escape(name) + r'\b', value, line)
        lines.append(line)
    return lines


def register(name, pixel):
    """Returns (type, number, relative) of a register name."""
    m = re.fullmatch(r'c\[\s*(\d+)\s*\]', name)
    if m:
        return 2, int(m.group(1)), False
    m = re.fullmatch(r'c\[\s*a0\.x\s*\+\s*(\d+)\s*\]', name)
    if m:
        return 2, int(m.group(1)), True
    if name == 'oPos':
        return 4, 0, False
    if name == 'oFog':
        return 4, 1, False
    if name == 'oPts':
        return 4, 2, False
    if name == 'a0':
        return 3, 0, False
    m = re.fullmatch(r'(oD|oT|r|v|c|t)(\d+)', name)
    if not m:
        raise ValueError('Register ' + name)
    kind, n = m.group(1), int(m.group(2))
    return {'r': 0, 'v': 1, 'c': 2, 't': 3, 'oD': 5, 'oT': 6}[kind], n, False


def dest(text, pixel, result_mod, shift):
    name, _, mask = text.partition('.')
    t, n, _ = register(name, pixel)
    m = 0xf
    if mask:
        m = 0
        for ch in mask:
            m |= 1 << COMP[ch]
    return 0x80000000 | (t << 28) | n | (m << 16) | (result_mod << 20) | ((shift & 0xf) << 24)


def source(text, pixel):
    mod = 0
    if text.startswith('1-'):
        mod, text = 6, text[2:]
    neg = text.startswith('-')
    if neg:
        text = text[1:]
    suffix = None
    for s in ('_bx2', '_bias', '_x2'):
        if s in text:
            suffix, text = s, text.replace(s, '')
    if suffix == '_bx2':
        mod = 5 if neg else 4
    elif suffix == '_bias':
        mod = 3 if neg else 2
    elif suffix == '_x2':
        mod = 8 if neg else 7
    elif neg:
        mod = 1
    m = re.fullmatch(r'(c\[[^\]]*\]|[A-Za-z]+\d*)(?:\.([xyzwrgba]+))?', text)
    if not m:
        raise ValueError('Quelle ' + text)
    t, n, rel = register(m.group(1), pixel)
    sw = m.group(2) or 'xyzw'
    sw = (sw + sw[-1] * 4)[:4]
    swizzle = sum(COMP[ch] << (2 * i) for i, ch in enumerate(sw))
    return 0x80000000 | (t << 28) | n | (swizzle << 16) | (mod << 24) | ((1 << 13) if rel else 0)


def assemble(text, defines=()):
    lines = preprocess(text, {d: '1' for d in defines})
    words = []
    pixel = None
    for line in lines:
        if pixel is None:
            m = re.fullmatch(r'(ps|vs)\.(\d)\.(\d)', line)
            if not m:
                raise ValueError('Version fehlt: ' + line)
            pixel = m.group(1) == 'ps'
            words.append((0xffff0000 if pixel else 0xfffe0000) | (int(m.group(2)) << 8) | int(m.group(3)))
            continue
        coissue = line.startswith('+')
        if coissue:
            line = line[1:].strip()
        op, _, rest = line.replace('	', ' ').partition(' ')
        args = [a.strip() for a in rest.split(',')] if rest.strip() else []
        parts = op.split('_')
        name, mods = parts[0], parts[1:]
        result_mod, shift = 0, 0
        for mod in mods:
            if mod == 'sat':
                result_mod |= 1
            elif mod == 'x2':
                shift = 1
            elif mod == 'x4':
                shift = 2
            elif mod == 'd2':
                shift = -1
            else:
                raise ValueError('Modifikator ' + mod)
        if name == 'sub' and not pixel:
            # the original vertex shader assembler (shipped Trees.vso) writes sub as add with a negated operand
            name = 'add'
            args[2] = args[2][1:] if args[2].startswith('-') else '-' + args[2]
        opcode = OPCODES[name]
        words.append(opcode | (0x40000000 if coissue else 0))
        if name == 'def':
            words.append(dest(args[0], pixel, 0, 0))
            for v in args[1:5]:
                words.append(struct.unpack('<I', struct.pack('<f', float(v)))[0])
            continue
        if args:
            words.append(dest(args[0], pixel, result_mod, shift))
            for a in args[1:]:
                words.append(source(a, pixel))
    words.append(0x0000ffff)
    return words


def find(file):
    for d in SHADER_DIRS:
        p = os.path.join(d, file)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(file)


def strip_tokens(words):
    """Instruction tokens without comments (assemblers add comment blocks)."""
    out = [words[0]]
    i = 1
    while i < len(words):
        t = words[i]
        if (t & 0xffff) == 0xfffe and not (t & 0x80000000):
            i += 1 + ((t >> 16) & 0x7fff)
            continue
        out.append(t)
        i += 1
    return out


def main():
    shaders = []
    for name, file in GAME_SHADERS:
        with open(find(file), encoding='latin-1') as f:
            shaders.append((name, file, assemble(f.read())))
    for name, file, defines in GAME_VARIANTS:
        with open(find(file), encoding='latin-1') as f:
            shaders.append((name, file + ' ' + ' '.join(defines), assemble(f.read(), defines)))
    for name, text in TEST_SHADERS.items():
        shaders.append((name, '(Test)', assemble(text)))
    # token arrays written directly in the code (the effects of the Direct3D 8 renderer)
    effects = open(EFFECTS_FILE, encoding='latin-1').read()

    def effect_words(array):
        m = re.search(r'static const DWORD ' + array + r'\[\]\s*=\s*\{(.*?)\};', effects, re.S)
        body = re.sub(r'//[^\n]*', '', m.group(1))
        words = []
        for v in re.finditer(r'D3DPS_VERSION\((\d+),\s*(\d+)\)|D3DPS_END\(\)|0x[0-9A-Fa-f]+', body):
            if v.group(1):
                words.append(0xffff0000 | (int(v.group(1)) << 8) | int(v.group(2)))
            elif v.group(0) == 'D3DPS_END()':
                words.append(0x0000ffff)
            else:
                words.append(int(v.group(0), 16))
        return words

    # the water shaders exist only there
    for array, name in (('riverWaterShader', 'WaterRiver_pso'), ('trapezoidWaterShader', 'WaterTrapezoid_pso')):
        shaders.append((name, 'DX8Effects.cpp ' + array, effect_words(array)))
    # the terrain, flat terrain, road, black & white and tree shaders there are copies of the game's files:
    # they must stay the same
    assembled = {file: words for name, file, words in shaders}
    copies_bad = 0
    for array, file in (('terrainShader', 'terrain.nvp'), ('terrainNoise1Shader', 'terrainnoise.nvp'),
                        ('terrainNoise2Shader', 'terrainnoise2.nvp'), ('roadNoise2Shader', 'roadnoise2.nvp'),
                        ('flatTerrain0Shader', 'fterrain0.nvp'), ('flatTerrainShader', 'fterrain.nvp'),
                        ('flatTerrainNoise1Shader', 'fterrainnoise.nvp'), ('flatTerrainNoise2Shader', 'fterrainnoise2.nvp'),
                        ('monochromeShader', 'monochrome.nvp'), ('treesShader', 'Trees.nvv')):
        ok = effect_words(array) == assembled[file]
        copies_bad += not ok
        print(f'DX8Effects.cpp {array} = {file}: {"gleich" if ok else "VERSCHIEDEN"}')
    if copies_bad:
        sys.exit(1)

    if len(sys.argv) > 2 and sys.argv[1] == '--check':
        bad = 0
        for name, file, words in shaders:
            if file == '(Test)' or ' ' in file:
                continue
            base = file.replace('.nvp', '.pso').replace('.nvv', '.vso')
            p = os.path.join(sys.argv[2], base)
            if not os.path.exists(p):
                print(f'{base}: keine Vergleichsdatei')
                continue
            data = open(p, 'rb').read()
            ref = strip_tokens(list(struct.unpack('<%dI' % (len(data) // 4), data)))
            ok = ref == words
            bad += not ok
            print(f'{base}: {"gleich" if ok else "VERSCHIEDEN"}')
            if not ok:
                print('  erwartet', [hex(w) for w in ref])
                print('  erzeugt ', [hex(w) for w in words])
        sys.exit(1 if bad else 0)

    out = os.path.join(ROOT, 'Core', 'Tools', 'MaterialTest', 'GameShaders.h')
    with open(out, 'w', newline='\n') as f:
        f.write('// GameShaders.h - generated by scripts/renderer/assemble-shaders.py, do not edit.\n')
        f.write('// Direct3D 8 bytecode of the game\'s shaders (assembled from the .nvp/.nvv sources)\n')
        f.write('// and of test shaders, for materialtest --scene shaders.\n\n#pragma once\n\n#include <cstdint>\n\nnamespace gameshaders\n{\n\n')
        for name, file, words in shaders:
            f.write(f'// {file}\n')
            f.write(f'inline const uint32_t {name}[] = {{\n')
            for i in range(0, len(words), 6):
                f.write('\t' + ', '.join(f'0x{w:08X}' for w in words[i:i + 6]) + ',\n')
            f.write('};\n\n')
        f.write('} // namespace gameshaders\n')
    print('geschrieben:', out)


if __name__ == '__main__':
    main()
