"""python vgl.py <Ziel.png> <Spalten> <Teiler> oben,unten,links,rechts Bild..."""
import sys,numpy as np; sys.path.insert(0,'D:/ZH-Messung/wt-aa/scripts/renderer/terrainhd'); from terrainhd import read_bmp,write_png
z,s,t=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); a=[int(x) for x in sys.argv[4].split(',')]; b=[read_bmp(f)[a[0]:a[1],a[2]:a[3]][::t,::t] for f in sys.argv[5:]]
while len(b)%s: b.append(b[0]*0)
write_png(z,np.ascontiguousarray(np.concatenate([np.concatenate(b[i:i+s],1) for i in range(0,len(b),s)])))
