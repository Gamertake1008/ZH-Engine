# bash rate.sh: Bildrate mit 400 Kaempfern, alte gegen neue Figuren im Wechsel, einzeln nacheinander
for r in 1 2; do for m in ../gla-luft/modneu modneu3; do
n=rate_$(basename $m)_$r; MOD=$m BILDER=150,1350 bash bilder.sh $n ZH_INF_WUSEL=1 ZH_GLA_KAMERA="31:1170,1320,0.9" | tail -1 | cut -c1-120
python - $n <<'P'
import glob,os,sys
f=sorted(glob.glob(f'D:/ZH-Messung/gla-inf/spiel/{sys.argv[1]}/*.bmp'),key=os.path.getmtime)[-2:]; s=os.path.getmtime(f[1])-os.path.getmtime(f[0]); print(sys.argv[1],len(f),'%.2f s = %.0f Bilder/s'%(s,1200/s))
P
done; done
