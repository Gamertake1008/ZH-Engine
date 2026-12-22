# bash bilder.sh <Name> [VAR=Wert...]
cd /d/ZH-Messung/gla-inf; n=$1; shift; mkdir -p spiel/$n; env "$@" ZH_INF_LOG=D:/ZH-Messung/gla-inf/log/$n.txt timeout 118 python ../werkzeuge/spiel-versteckt.py generalszh-glainf.exe ${MOD:-mod} $BILDER spiel/$n 1600 900
