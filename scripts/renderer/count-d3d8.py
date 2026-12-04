"""Counts the places that talk to Direct3D 8 directly instead of through the renderer.

The Direct3D 11 renderer can only replace Direct3D 8 once no game code holds or calls
the Direct3D 8 device itself. This lists, per file, the lines that do:
  - get the device (DX8Wrapper::_Get_D3D_Device8, _Get_D3D8, a stored device pointer),
  - call a Direct3D 8 interface method directly (device, texture, surface, buffer),
  - use Direct3D 8 interface types (IDirect3D*8, LPDIRECT3D*8).
Calls through DX8Wrapper (Set_DX8_Render_State, ...) and the Renderer interface are fine:
those are the seam where Direct3D 11 takes over.

Usage: python scripts/renderer/count-d3d8.py [--files]
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SCAN = ['Core', os.path.join('GeneralsMD', 'Code')]
SKIP_PARTS = {'Tools', 'build', 'Render', 'RHI'}  # tools and the new renderer itself
# The Direct3D 8 backend is allowed to talk to Direct3D 8: it is what gets replaced.
BACKEND = {'dx8wrapper.cpp', 'dx8wrapper.h', 'DX8Backend.cpp', 'dx8caps.cpp', 'dx8caps.h'}

PATTERN = re.compile(
    r'_Get_D3D_Device8\s*\(|_Get_D3D8\s*\(|\bm_pDev\b|\bpDev\b|IDirect3D\w*8|LPDIRECT3D\w*8'
    r'|->\s*(Set(RenderState|TextureStageState|Texture|Transform|VertexShader|PixelShader|StreamSource|Indices'
    r'|VertexShaderConstant|PixelShaderConstant|Light|Material|Viewport|RenderTarget)'
    r'|Draw(Indexed)?Primitive(UP)?|LockRect|UnlockRect|CopyRects|GetSurfaceLevel'
    r'|Create(VertexBuffer|IndexBuffer|Texture|PixelShader|VertexShader|ImageSurface))\s*\(')


def main():
    per_file = {}
    for base in SCAN:
        for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, base)):
            dirnames[:] = [d for d in dirnames if d not in SKIP_PARTS]
            for name in filenames:
                if not name.endswith(('.cpp', '.h')) or name in BACKEND:
                    continue
                path = os.path.join(dirpath, name)
                with open(path, encoding='utf-8', errors='replace') as f:
                    lines = [l for l in f if PATTERN.search(l) and not l.lstrip().startswith('//')]
                if lines:
                    per_file[os.path.relpath(path, ROOT)] = len(lines)
    total = sum(per_file.values())
    if '--files' in sys.argv:
        for path, count in sorted(per_file.items(), key=lambda kv: -kv[1]):
            print(f'{count:5d}  {path}')
    print(f'{total} Zeilen in {len(per_file)} Dateien sprechen Direct3D 8 direkt an')


if __name__ == '__main__':
    main()
