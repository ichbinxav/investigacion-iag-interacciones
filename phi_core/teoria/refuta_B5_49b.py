"""Refutacion 49, segunda parte: comprobacion directa del contraejemplo sin la reduccion, y falsas alarmas con la prueba del autor (vive, careo)."""
import os,itertools as I,importlib.util as iu
from fractions import Fraction as F
s=iu.spec_from_file_location('m49',os.path.join(os.path.dirname(os.path.abspath(__file__)),'49_experimento.py')); M=iu.module_from_spec(s); s.loader.exec_module(M)
for k,f,m,w in ((5,(0,0,0,1,2),3,6),(6,(0,0,0,0,1,2),4,8)):
    c=[0]*k; N=0
    for h in I.permutations(range(k)):
        for o in range(k):
            for _ in range(w): o=h[f[o]]
            c[o]+=1; N+=1
    c.sort(reverse=True); print('k',k,'f',f,'espera',w,'exceso exacto',F(sum(c[:m]),N)-F(m,k),'conjetura',F(k-2,k*k))
for k,f,w in ((5,(0,0,0,1,2),8),(5,(0,0,0,1,2),6),(6,(0,0,0,1,2,3),12),(6,(0,0,0,0,1,2),8)):
    r=lambda k,m,H,a,o,h: f[o]
    for n in (20,60):
        x=0
        for sem in range(200):
            P,T=M.vive(r,k,n,w,0.,sem); x+=M.careo(P,k)[0]>=.01 and M.careo(T,k)[0]<.01
        print('reflejo',f,'espera',w,'torsiones',n,'declarado FIN',x/200,flush=True)
