"""Counts Direct3D 8 terms outside the Direct3D 8 backend.

The Direct3D 8 renderer was deleted after the port (engine dx11 8ae035f9b is the last one
with it): every group is 0 now, the script stays as a guard.

Goal of the Direct3D 11 port: the game and the engine speak only neutral renderer
terms (Renderer, WW3DFormat, ShaderClass, named effects ...). Direct3D 8 types,
constants and functions may appear only in the Direct3D 8 backend, which is
deleted at the end. Then a native Direct3D 11 backend can stand next to it
without any translation of Direct3D 8 state.

Counted per line (comments ignored):
  - Direct3D / D3DX names:  D3D..., IDirect3D..., LPDIRECT3D..., Direct3DCreate8
  - DX8Wrapper functions named after Direct3D 8 (Set_DX8_Render_State, _Get_D3D_Device8 ...),
    Get_/Peek_D3D_..., Get_DX8_Vertex/Index_Buffer
Also shown: files that include d3d8.h / d3dx8*.h or a header of the DX8 core, and lines that call
DX8Wrapper at all (the wrapper itself has to leave the game code as well; TheSuperHackers
move it to the neutral Renderer interface).

Groups:
  Ziel      Core + GeneralsMD engine and game code. Must reach 0.
  DX8-Kern  dx8wrapper, dx8caps, drawstatelog, formconv: Direct3D 8 implementation
            that goes into the backend or is deleted. Shown, not part of the goal.
  Editoren  WorldBuilder, W3DView, ParticleEditor ... Shown apart (ported later).
Generals/Code (the base game without Zero Hour) is not scanned: it is not needed for
Zero Hour, is not ported and is not built (RTS_BUILD_GENERALS is OFF).
Not counted: Backend/DX8Backend.cpp and DX8Effects.cpp, the new renderer (RHI, Render), the check library
RenderCheck (reproduction of Direct3D 8, never linked by the game) and the test
tools that compare against real Direct3D 8 (MaterialTest, SurfaceOpsTest, RHITest,
ImageDiff, D3DXMathTest).

Usage: python scripts/renderer/count-d3d-terms.py [--files] [--group NAME] [--lines FILE]
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
TREES = ['Core', os.path.join('GeneralsMD', 'Code')]
SKIP_DIRS = {'build', 'RHI', 'Render', 'RenderCheck', 'MaterialTest', 'SurfaceOpsTest', 'RHITest', 'ImageDiff', 'D3DXMathTest'}
BACKEND = {'DX8Backend.cpp', 'DX8Effects.cpp'}
DX8_CORE = {'dx8wrapper.cpp', 'dx8wrapper.h', 'dx8caps.cpp', 'dx8caps.h',
            'drawstatelog.cpp', 'drawstatelog.h', 'formconv.cpp', 'formconv.h'}

TERM = re.compile(
    r'\b(?:D3D[A-Z0-9_]\w*|IDirect3D\w*|LPDIRECT3D\w*|Direct3DCreate8)\b'
    r'|\bDX8Wrapper\s*::\s*\w*(?:DX8|D3D)\w*'
    r'|\b_?(?:Get|Peek)_D3D_\w*'
    r'|\bGet_DX8_(?:Vertex|Index)_Buffer\b'
    # Direct3D 8 interface methods called on a pointer whose type is declared elsewhere
    # (engine methods use underscores, Set_Texture, so these names are Direct3D only).
    r'|->\s*(?:Set(?:RenderState|TextureStageState|Texture|Transform|VertexShader|PixelShader'
    r'|StreamSource|Indices|VertexShaderConstant|PixelShaderConstant|Light|Material|Viewport|RenderTarget)'
    r'|Draw(?:Indexed)?Primitive(?:UP)?|LockRect|UnlockRect|CopyRects|GetSurfaceLevel|GetRenderTarget'
    r'|GetDepthStencilSurface|TestCooperativeLevel|Present'
    r'|Create(?:VertexBuffer|IndexBuffer|Texture|PixelShader|VertexShader|ImageSurface))\s*\(')
WRAPPER = re.compile(r'\bDX8Wrapper\s*::')
# also with a folder in front ("WW3D2/dx8wrapper.h"). Every header of the DX8 core counts:
# each brings d3d8.h (dx8caps.h was missed until 2026-12-08, nine files still included it).
INCLUDE = re.compile(r'#\s*include\s*[<"](?:[\w.]+[/\\])*(?:d3d8\w*|d3dx8\w*|dx8wrapper|dx8caps|drawstatelog|formconv)\.h[>"]', re.IGNORECASE)


def strip_comments(text):
    """Removes // and /* */ comments and the contents of string literals, keeps line breaks.
    (Texts such as the localisation key "ERROR:D3DFailurePrompt" are no Direct3D use.)"""
    out = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == '"' or c == "'":
            j = i + 1
            while j < n and text[j] != c and text[j] != '\n':
                j += 2 if text[j] == '\\' else 1
            out.append(c + c)
            i = j + 1
        elif text.startswith('//', i):
            j = text.find('\n', i)
            i = n if j < 0 else j
        elif text.startswith('/*', i):
            j = text.find('*/', i + 2)
            j = n if j < 0 else j + 2
            out.append('\n' * text.count('\n', i, j))
            i = j
        else:
            out.append(c)
            i += 1
    return ''.join(out)


IF_ZERO = re.compile(r'^\s*#\s*if\s+0\b')
IF_ANY = re.compile(r'^\s*#\s*if(?:def|ndef)?\b')
ELSE = re.compile(r'^\s*#\s*(?:else|elif)\b')
ENDIF = re.compile(r'^\s*#\s*endif\b')


def blank_if_zero(lines):
    """Blanks the lines inside '#if 0' blocks (up to the matching #else/#elif/#endif):
    the compiler never sees them, so they are no Direct3D use. Line numbers stay."""
    out = []
    depth = 0  # > 0 while inside an '#if 0' block, counts nested #if
    for line in lines:
        if depth == 0:
            if IF_ZERO.match(line):
                depth = 1
                out.append('')
            else:
                out.append(line)
            continue
        if IF_ANY.match(line):
            depth += 1
        elif ENDIF.match(line):
            depth -= 1
        elif depth == 1 and ELSE.match(line):
            depth = 0  # the #else part is compiled
        out.append('')
    return out


def group_of(rel):
    parts = rel.split(os.sep)
    name = parts[-1]
    if name in BACKEND:
        return None
    if 'Tools' in parts:
        return 'Editoren'
    if name in DX8_CORE:
        return 'DX8-Kern'
    return 'Ziel'


def scan():
    result = {}  # rel -> (group, [(lineno, text)], includes)
    for tree in TREES:
        for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, tree)):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for name in filenames:
                if not name.endswith(('.cpp', '.h', '.inl')):
                    continue
                path = os.path.join(dirpath, name)
                rel = os.path.relpath(path, ROOT)
                group = group_of(rel)
                if group is None:
                    continue
                with open(path, encoding='utf-8', errors='replace') as f:
                    raw = f.read()
                includes = bool(INCLUDE.search(raw))
                code = blank_if_zero(strip_comments(raw).split('\n'))
                original = raw.split('\n')
                hits = [(i + 1, original[i].strip()) for i, l in enumerate(code)
                        if not l.lstrip().startswith('#include') and TERM.search(l)]
                wrapper = sum(1 for l in code if WRAPPER.search(l))
                if hits or includes or wrapper:
                    result[rel] = (group, hits, includes, wrapper)
    return result


def main():
    args = sys.argv[1:]
    result = scan()
    if '--lines' in args:
        want = args[args.index('--lines') + 1].replace('/', os.sep)
        for rel, (_, hits, _, _) in result.items():
            if rel.endswith(want):
                print(f'== {rel}')
                for no, text in hits:
                    print(f'{no:6d}  {text}')
        return
    only = args[args.index('--group') + 1] if '--group' in args else None
    if '--files' in args:
        rows = [(len(h), g, rel, inc, w) for rel, (g, h, inc, w) in result.items() if not only or g == only]
        print(' D3D  Wrapper Gruppe')
        for count, g, rel, inc, w in sorted(rows, key=lambda r: (r[1], -r[0], -r[4])):
            print(f'{count:5d} {w:5d}    {g:9s} {"[inc] " if inc else "      "}{rel}')
        print()
    for g in ('Ziel', 'DX8-Kern', 'Editoren'):
        files = {rel: v for rel, v in result.items() if v[0] == g}
        lines = sum(len(v[1]) for v in files.values())
        with_terms = sum(1 for v in files.values() if v[1])
        includes = sum(1 for v in files.values() if v[2])
        wrapper = sum(v[3] for v in files.values())
        print(f'{g:9s} {lines:5d} Zeilen mit D3D-Begriffen in {with_terms:3d} Dateien;'
              f' {includes:3d} Dateien binden D3D8/dx8wrapper.h ein; {wrapper:5d} Zeilen rufen DX8Wrapper')


if __name__ == '__main__':
    main()
