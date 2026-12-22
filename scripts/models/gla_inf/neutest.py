from trupp import *; import time
for n in('rebell','mg','loewe','kell'):
    t=time.time(); f=ALLE[n](); X=fertig(f,n,1024); print(n,'Dreiecke',sum(len(x[3]) for x in X[:2]),'Ecken',sum(len(x[0]) for x in X[:2]),'Punkte/Einheit %.0f %.0f'%f.D,'%.0f s'%(time.time()-t))
