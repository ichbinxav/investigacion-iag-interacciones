"""Prueba exhaustiva: todos los automatas de hasta 3 estados, 2 etiquetas, reglas x, x?, ?x (minimos y numerados en anchura)."""
import sys,json,time,pathlib
A=pathlib.Path(__file__).parent;sys.path[:0]=[str(A),str(A/'original')]
from estandar import *
from comun import *
from calibra import G,optimize
from original_check import check
def todos(N):
    for m in range(1,N+1):
        R=['x']+[f for s in range(m) for f in('x'+chr(65+s),chr(65+s)+'x')]
        for t in product(R,repeat=2*m):
            p=[list(t[2*i:2*i+2]) for i in range(m)]
            if minimiza(p)==p:yield p
N,parte,de=map(int,sys.argv[1:4]);cuenta={};t0=time.time();nm=0;malos=[]
for i,p in enumerate(todos(N)):
    if i%de!=parte:continue
    nm+=1;q=lambda w:salida(p,w)
    for a in('L*','TTT'):
        for b in PRUEBAS:
            h,d=certifica(a,b,'lex',2,q,N);cuenta[a+b]=cuenta.get(a+b,0)+d['consultas']
            if equivalentes(h,p) is not None or len(h)!=len(p):malos.append((a,b,p))
    c,h=optimize(G,2,q,bound=N,walk=True);cuenta['compacto']=cuenta.get('compacto',0)+c['queries']
    if c['status']!='ready' or equivalentes(c['model'],p) is not None or not check(c['model'],N,c['ids'],h):malos.append(('compacto','',p))
print(json.dumps(dict(N=N,parte=parte,de=de,automatas=nm,errores=len(malos),primeros=malos[:3],consultas=cuenta,seg=round(time.time()-t0))))
