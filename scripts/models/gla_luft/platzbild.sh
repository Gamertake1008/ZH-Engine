# bash platzbild.sh <zoom> [schaden] : nimmt die vier GLA-Flugplaetze im Spiel auf (eigener Desktop) -> platz_<zoom>-<schaden>.png
cd /d/ZH-Messung/gla-luft; ln -f test/AAGlaPlatz.big modtest/ZZGlaPlatz.big; Z=$1-${2:-0}
[ -n "$2" ] && export ZH_BAU_SCHADEN=$2
ZH_BAU_SZENE=1 ZH_BAU_ZOOM=$1 timeout 110 python D:/ZH-Messung/werkzeuge/spiel-versteckt.py generalszh-bauszene2.exe modtest 238,278,308,328 spiel/p$Z 1920 1080
python - $Z <<'PY'
import sys,numpy as np; sys.path.insert(0,'D:/ZH-Messung/wt-aa/scripts/renderer/terrainhd'); from terrainhd import read_bmp,write_png
z=sys.argv[1]; b=[read_bmp(f'spiel/p{z}/frame_{n:06d}.bmp')[60:860,260:1660] for n in(238,328,278,308)]; write_png(f'platz_{z}.png',np.ascontiguousarray(np.concatenate([np.concatenate(b[:2],1),np.concatenate(b[2:],1)])))
PY
