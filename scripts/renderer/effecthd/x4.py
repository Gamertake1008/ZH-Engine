"""Run Real-ESRGAN over <work>/in in small groups and check every picture against its original.

  x4.py <realesrgan-ncnn-vulkan.exe> <work> [group size, 60]      -> <work>/x4/*.png

In one long run the graphics card can start to give back noise for all pictures that follow (seen 2026-12-30, 2690 of
2774), with exit code 0. So: a picture counts when it looks like the original once made small again, or when a second
run gives exactly the same. What is there already and good is kept, so the script can go on after a stop.
"""
import glob, os, subprocess, sys, tempfile, shutil, time
import numpy as np
from PIL import Image

GOOD, POSSIBLE = 8, 25   # mean difference of 255


def off(src, dst):
    try: e = Image.open(dst).convert('RGB')
    except OSError: return 999.0
    i = Image.open(src).convert('RGB')
    if e.size != (4 * i.size[0], 4 * i.size[1]): return 999.0
    return float(np.abs(np.asarray(e.resize(i.size, Image.BOX)).astype(int) - np.asarray(i)).mean())


def main(exe, work, group=60):
    out = work + '/x4'; os.makedirs(out, exist_ok=True); start = time.time()
    names = sorted(os.path.basename(p) for p in glob.glob(work + '/in/*.png'))
    todo = [n for n in names if off(f'{work}/in/{n}', f'{out}/{n}') > GOOD]; print(len(names), 'pictures, to do', len(todo), flush=True)
    seen, twice = {}, []
    for attempt in range(6):
        again = []
        for k in range(0, len(todo), group):
            part = todo[k:k + group]
            with tempfile.TemporaryDirectory() as t:
                os.makedirs(t + '/i'); os.makedirs(t + '/o')
                for n in part: shutil.copy(f'{work}/in/{n}', t + '/i')
                subprocess.run([exe, '-i', t + '/i', '-o', t + '/o', '-n', 'realesrgan-x4plus', '-f', 'png', '-j', '1:1:2'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                for n in part:
                    d = off(f'{work}/in/{n}', f'{t}/o/{n}'); same = None
                    if GOOD < d <= POSSIBLE:
                        now = np.asarray(Image.open(f'{t}/o/{n}').convert('RGB')); same = n in seen and np.array_equal(seen[n], now); seen[n] = now
                    if d <= GOOD or same:
                        shutil.copy(f'{t}/o/{n}', out)
                        if same: twice.append((n, round(d, 1)))
                    else: again.append(n)
        print('run', attempt + 1, 'again', len(again), int(time.time() - start), 's', flush=True)
        todo = again
        if not todo: break
    print('left', len(todo), todo[:10], '; same twice', twice)
    return 1 if todo else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:4])))
