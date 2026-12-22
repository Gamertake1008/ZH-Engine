cd /d/ZH-Messung/wt-aa; python -I GameData/Judgement/judgement_big.py C:/Users/leonh/Desktop/game D:/ZH-Messung/gla-inf/test/$1.big | tail -1; cd ../gla-inf; ln -f test/$1.big modneu3/JudgementDaten.big
rm -f spiel/$1/frame_*.bmp; MOD=modneu3 BILDER=1016,1024,1032,1040,1048,1056,1072,1088 bash bilder.sh $1 ZH_GLA_KAMERA="31:855,1550,0.45" | tail -2 | head -1
python vgl.py v_$1.png 2 1 0,560,100,1400 spiel/$1/frame_*.bmp; grep -E "^(1040|1060|1080|1100|1120|1160) (Sprueher|Giftwerfer|Skorp)" log/$1.txt
