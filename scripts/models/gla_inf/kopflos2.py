"""python kopflos.py <Name> <Replay> <Sekunden> [VAR=Wert ...]: Spiel ohne Fenster, Protokoll log/<Name>.txt"""
import sys,os,subprocess,time
n,r,s,*v=sys.argv[1:]; g='D:/ZH-Engine-Test-x64-3b/'; os.makedirs('log',exist_ok=True); e=dict(os.environ,**dict(x.split('=') for x in v)); t=time.time()
p=subprocess.Popen([g+'generalszh-auswert.exe','-headless','-mute','-setCwd',r'C:\Users\leonh\Desktop\game','-mod',os.path.abspath(os.environ.get("MOD","mod")),'-ignoreReplaySyncErrors','-replay','pruefluecken\\'+r+'.rep'],cwd=g,env=e,stdout=open(f'log/{n}.aus','w'),stderr=subprocess.STDOUT,creationflags=0x08004000)
try: c=p.wait(float(s))
except subprocess.TimeoutExpired: p.kill(); c='Zeit um'
print(n,'Ende',c,'%.0f s'%(time.time()-t)); print(''.join(open(f'log/{n}.aus',errors='replace').readlines()[-4:]))
