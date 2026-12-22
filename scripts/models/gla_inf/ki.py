"""python ki.py: Partie nur mit GLA-Computergegnern zweimal, ohne Fenster -> gleiche Pruefsummen? und was bauen sie?"""
import subprocess,os,time,re,collections; from concurrent.futures import ThreadPoolExecutor
g='D:/ZH-Engine-Test-x64-3b/'
def lauf(i):
    t=time.time(); p=subprocess.run([g+'generalszh-glainf.exe','-headless','-mute','-setCwd',r'C:\Users\leonh\Desktop\game','-mod',os.path.abspath(os.environ.get('MOD','mod')),'-ignoreReplaySyncErrors','-replay','pruefluecken\\tournament-city.rep'],cwd=g,env=dict(os.environ,ZH_GLA_KI='1',ZH_GLA_LOG=os.path.abspath(f'log/ki{i}.txt')),capture_output=True,text=True,errors='replace',timeout=115,creationflags=0x08004000)
    open(f'log/ki{i}.aus','w').write(p.stdout); return p.returncode,re.findall(r'Mismatch.*',p.stdout),time.time()-t
with ThreadPoolExecutor(2) as x: a,b=x.map(lauf,(1,2))
print('GLEICH' if a[:2]==b[:2] else 'ANDERS','Ende',a[0],b[0],'Pruefsummen',len(a[1]),len(b[1]),'%.0f/%.0f s'%(a[2],b[2])); L=[open(f'log/ki{i}.txt').read() for i in(1,2)]; print('Protokolle gleich',L[0]==L[1])
c=collections.Counter(re.findall(r'NEU (\S*JudgementGla\S*) \d+ Spieler (\d+)',L[0])); print('\n'.join(f'{k[1]} {k[0]} {v}' for k,v in sorted(c.items(),key=lambda x:(x[0][1],x[0][0])))); print('letztes Bild',L[0].rstrip().split('\n')[-1][:60])
