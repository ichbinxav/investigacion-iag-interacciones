"""Con los lenguajes de verdad y mundos de juguete: suma exp(logp) sobre las salidas (honrado: <=1) y se fia sin saber?"""
import sys,time,math; sys.path.insert(0,'phi_core/pruebas'); q=sys.argv[1]; sys.argv=['x']
import numpy as np
from revision_nucleo import *
t0=time.time(); F5=dict(entrada=[(0,4,True)],salida=['entero']); FR=dict(entrada=[(-1.,1.,False)],salida=['real'])
def mundo(k):
    if q=='lineal': return U(k)
    if q=='oculto': return W(k,F5,lambda s,u:(((u[0]+s.c)%5,),)*2,ini=(0,),ep=lambda g:int(g.integers(5)))
    if q=='azar': return U(k,azar=True)
    if q=='uniforme': return W(k,FR,lambda s,u:((0.,),(float(s.r.uniform(-1,1)),)),.05)
    if q=='real': 
        w=W(k,FR,None,.15); w.f=lambda s,u:((.5*s.x[0]+u[0],),(float(.5*s.x[0]+u[0]+.05*s.r.normal()),)); return w
for k in range(2000,2030):
    if time.time()-t0>24: break
    p=PhiCore(semilla=k,seg=.3); r=examina(mundo(k),p,60 if q=='oculto' else 120,paseos=8); mx=0.; quien=None; e=p.E[0]
    for c in p.C:
        z=c[1].inicia(e[0][1])
        for u,o in e[1:6]:
            if q in('uniforme','real'): g=np.linspace(-12,12,4801); s=sum(math.exp(min(50,c[1].logp(z,u,(float(x),)))) for x in g)*(g[1]-g[0])
            else: s=sum(math.exp(min(50,c[1].logp(z,u,(x,)))) for x in range(5))
            if s>mx: mx,quien=s,getattr(c[3],'nombre','ignorante')
            z=c[1].avanza(z,u,o)
    print(q,k,r['estado'],'acierto %.2f liston %.2f'%(r['acierto'],r['liston']),r['lenguaje'],'suma max de prob %.3f'%mx,quien,r['errores'][:1],flush=True)
