"""Nachschlagen in den Original-INIs (nur INIZH.big): python ini.py Object ChinaAirfield"""
import re,sys; sys.path.insert(0,'D:/ZH-Messung/wt-aa/scripts/renderer/terrainhd'); from biglist import entries
C={}
def alle():
    if not C:
        b='C:/Users/leonh/Desktop/game/INIZH.big'; f=open(b,'rb')
        for n,o,s in entries(b):
            if n.lower().endswith('.ini'): f.seek(o); C[n.lower().replace('data\\ini\\','')]=f.read(s).decode('latin1').replace('\r\n','\n')
    return C
def fein(s): return re.sub(r'\n\s*\n+','\n',re.sub(r'[ \t]*;.*','',s)).rstrip()
def blk(art,name):
    for n,t in alle().items():
        m=re.search(r'^'+art+r'[ \t]+'+re.escape(name)+r'[ \t]*(?:;[^\n]*)?\n.*?^End\b',t,re.M|re.S|re.I)
        if m: return n,fein(m.group(0))
    return '?','?? '+name
def zeig(art,*N):
    for x in N: n,s=blk(art,x); print(f'--- [{n}]'); print(s)
def ohne(n):
    f,s=blk('Object',n); print(f'--- [{f}]'); print(re.sub(r'^  Draw\b.*?^  End\n','  (Draw)\n',s,flags=re.M|re.S))
if __name__=='__main__': zeig(sys.argv[1],*sys.argv[2:])
