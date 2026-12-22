import re,collections,sys
D=collections.defaultdict(list)
for l in open('log/kampf.txt'):
    m=re.match(r'(\d+) (\w+) (lebt|weg) L(\d+) Ziel (-?\d+) (\S+) M(-?\d+)( getarnt)?( greift an)? Zwei (-?\d+) Zielentdeckt (\d)',l)
    if m: D[m[2]].append((int(m[1]),m[3][0]+m[4],int(m[5]),m[6].replace('JudgementGlaInf',''),min(int(m[7]),99),'T' if m[8] else '',m[10],m[11]))
for n,L in D.items():
    o=[]; v=None
    for x in L:
        k=(x[1][0],x[2],x[3],x[6])
        if k!=v: o.append(x); v=k
    print(n,' '.join(f'{x[0]}:{x[1]}/{x[2]} {x[3] if i==0 or x[3]!=o[i-1][3] else ""} m{x[4]}{x[5]} z{x[6]} e{x[7]}' for i,x in enumerate(o))[:700])
