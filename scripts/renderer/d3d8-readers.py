"""Lists every object file of the build that reads a Direct3D 8 / D3DX 8 header.

The header count of count-d3d-terms.py sees only #include lines in the sources. This
script asks the build itself: Ninja records for each object file every header the
compiler read (ninja -t deps), including those that came in through other headers or
a precompiled header. Run after a build (Release, Ninja Multi-Config).

    python scripts/renderer/d3d8-readers.py            # grouped by target, game targets in full
    python scripts/renderer/d3d8-readers.py --all      # every object file

Expected today (Weg Schritt 6, DirectX11 plan in the vault): in the game only the
Direct3D 8 renderer z_ww3d2_dx8 and the Bezier flight path in z_gameengine (game logic,
D3DX math until step 9); besides them WorldBuilder, W3DView and the check tools.
Exit code 1 if another game target reads one.
"""
import argparse
import collections
import glob
import os
import subprocess
import sys

HEADERS = {'d3d8.h', 'd3d8types.h', 'd3d8caps.h', 'd3dx8.h', 'd3dx8core.h', 'd3dx8math.h',
           'd3dx8tex.h', 'd3dx8mesh.h', 'd3dx8effect.h', 'd3dx8shape.h'}
# Targets that may read them, and in the game which of their sources.
ALLOWED = {
    'z_ww3d2_dx8': None,  # all of it: the Direct3D 8 renderer
    'z_gameengine': {'BezierSegment.cpp.obj', 'BezFwdIterator.cpp.obj', 'DumbProjectileBehavior.cpp.obj'},
}
TOOLS = {'z_worldbuilder', 'z_w3dview', 'core_materialtest', 'core_surfaceopstest', 'core_d3dxmathtest'}
GAME_TARGETS = {'z_generals', 'z_ww3d2', 'z_ww3d2_dx8', 'z_gameengine', 'z_gameenginedevice',
                'z_wwaudio', 'z_wwdownload'}


def find_ninja():
    for pattern in (r'C:\Program Files\Microsoft Visual Studio\*\*\Common7\IDE\CommonExtensions'
                    r'\Microsoft\CMake\Ninja\ninja.exe',):
        hits = sorted(glob.glob(pattern))
        if hits:
            return hits[-1]
    return 'ninja'


def target_of(obj):
    path = obj.replace('\\', '/')
    if 'CMakeFiles/' not in path:
        return '?'
    return path.split('CMakeFiles/')[1].split('.dir/')[0]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--build-dir', default=os.path.join(os.path.dirname(__file__), '..', '..', 'build', 'win32'))
    parser.add_argument('--all', action='store_true')
    args = parser.parse_args()

    out = subprocess.run([find_ninja(), '-C', args.build_dir, '-f', 'build-Release.ninja', '-t', 'deps'],
                         capture_output=True, text=True, errors='replace').stdout
    readers = collections.OrderedDict()
    current = None
    for line in out.splitlines():
        if not line.startswith(' ') and ': #deps' in line:
            current = line.split(': #deps')[0].strip()
            continue
        name = line.strip().replace('\\', '/').rsplit('/', 1)[-1].lower()
        if current and name in HEADERS:
            readers.setdefault(current, set()).add(name)

    by_target = collections.defaultdict(list)
    for obj in readers:
        by_target[target_of(obj)].append(obj.replace('\\', '/').rsplit('/', 1)[-1])

    bad = []
    for target in sorted(by_target):
        files = sorted(by_target[target])
        allowed = ALLOWED.get(target, 'tool' if target in TOOLS else ())
        if allowed is None or allowed == 'tool':
            unexpected = []
        else:
            unexpected = [f for f in files if f not in allowed]
        bad += [(target, f) for f in unexpected]
        print(f'{len(files):4d}  {target}')
        if args.all or target in GAME_TARGETS:
            for f in files:
                print(f'        {f}{"   <-- unexpected" if f in unexpected else ""}')
    if bad:
        print(f'\n{len(bad)} object file(s) read Direct3D 8 outside the allowed places.')
        return 1
    print('\nOK: only the allowed places read Direct3D 8.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
