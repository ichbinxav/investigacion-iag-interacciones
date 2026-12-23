import math,json,itertools,re,io,contextlib,numpy as np
out={}
def anota(k,v): out[k]=v; json.dump(out,open('calendario3.json','w'),indent=1,default=float); print(k,json.dumps(v,default=float),flush=True)
src=open('../simulacion/prueba.py').read().split("# ---------- P1 ----------")[1].split("for D in (1., 8., 24.):")[0]
E10=.10;ANYO=8760.0
def guarda(k,v): pass
exec(src)
G=max(h['r']+h['amp']*W for h in aj); D=1.;tope=24.
prop=lambda y:np.minimum(tope,D+np.maximum(0,-y)/G)
def rit(cs): # cs crecientes en log
    def f(y):
        e=np.full(len(y),D)
        for c in sorted(cs,reverse=True): e=np.where(y<=c,min(tope,D-c/G),e)
        return e
    return f
def tab(y):
    q=np.ceil(np.exp(y)*256); k=np.minimum(15,(q//16)); return np.where(q<256,np.minimum(tope,D+np.floor(np.log(16/(k+1))/G*16)/16),D)
gr=np.log(np.linspace(.3,.93,10)); cost=lambda cs:prueba(aj,rit(cs),5)[:,0].sum()
fin=np.log(np.linspace(.2,.98,40)); c1=(math.log(.66),)
c2=min(itertools.combinations(gr,2),key=cost)
Z={k:prueba(ex,f,6) for k,f in(('propuesta',prop),('tabla16',tab),('dos',rit(c1)),('tres',rit(c2)))}
P=Z['propuesta'][:,0].sum()
anota('calendario D=1',{k:dict(lecturas=v[:,0].sum(),ahorro_propuesta=1-P/v[:,0].sum(),tarde=int((v[:,2]>D+1e-6).sum())) for k,v in Z.items()}|{'umbral_tres':np.exp(c2).tolist()})
