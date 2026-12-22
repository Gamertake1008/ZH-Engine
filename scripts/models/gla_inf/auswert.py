"""python auswert.py <log>: Tabelle je Spieler: gebaut, verloren, Abschuesse, Schaden"""
import sys,collections as C
S={};neu=C.Counter();tot=C.Counter();kill=C.Counter();ziel=C.defaultdict(C.Counter);sch={};erst={}
for l in open(sys.argv[1]):
    w=l.split()
    if w[0]=='SPIELER': S[int(w[1])]=(w[2],w[4] if len(w)>4 else w[3]); print(l.strip())
    elif len(w)>1 and w[1]=='GELD': print(l.strip())
    elif w[1]=='NEU': neu[w[2],w[3]]+=1; erst.setdefault((w[2],w[3]),int(w[0]))
    elif w[1]=='TOT':
        tot[w[2],w[3]]+=1; k=(w[6],w[7])
        if w[6]!=w[2]: kill[k]+=1; ziel[k][w[3]]+=1
    elif w[1]=='SCHADEN': sch[(w[2],w[3],w[4])]=float(w[5])
for sp in sorted({a for a,_ in neu},key=int):
    print('=== Spieler',sp,S.get(int(sp)))
    for (a,n),z in sorted(neu.items(),key=lambda x:erst[x[0]]):
        if a==sp and int(sp)>0 and not any(q in n for q in('Hulk','Debris','Wrack','Marker','Dummy','Tree','Fence')):
            d={t:round(v) for (x,m,t),v in sch.items() if x==a and m==n}; print(f'{erst[a,n]/1800:5.1f}min {n:46} gebaut {z:3} verloren {tot[a,n]:3} Abschuesse {kill[a,n]:3} Schaden {d or ""} {dict(ziel[a,n].most_common(3)) or ""}')
