# bash spielbild.sh <zoom> : nimmt die vier Fluggeraete im Spiel auf (eigener Desktop) -> spiel_<zoom>.png
cd /d/ZH-Messung/gla-luft; ln -f test/AAGlaLuft.big modtest/ZZGlaLuft.big
ZH_BAU_SZENE=1 ZH_BAU_EINHEITEN=1 ZH_BAU_ZOOM=$1 ZH_BAU_SCHADEN=${2:-0} timeout 110 python D:/ZH-Messung/werkzeuge/spiel-versteckt.py generalszh-bauszene2.exe modtest 228,248,258,308 spiel/z$1-${2:-0} 1600 900
python - $1-${2:-0} <<'PY'
import sys,numpy as np; sys.path.insert(0,'D:/ZH-Messung/wt-aa/scripts/renderer/terrainhd'); from terrainhd import read_bmp,write_png
z=sys.argv[1]; b=[read_bmp(f'spiel/z{z}/frame_{n:06d}.bmp')[100:640,380:1220] for n in(228,248,258,308)]; write_png(f'spiel_{z}.png',np.ascontiguousarray(np.concatenate([np.concatenate(b[:2],1),np.concatenate(b[2:],1)])))
PY
