"""Rival añadido DESPUÉS de ver el examen: ClipAudit (1701.08312), a-b >= beta*sqrt(a+b), con beta calibrada exacta al 1 % para N=40. Sorteos nuevos."""
import re, json
src=open('prueba.py').read(); i=src.index('# comprobación exhaustiva'); j=src.index('rng=np.random'); k=src.index('aj=mezcla(4000)')
exec(src[:i]+src[j:k].replace('20261223','777').replace('EMP=sint','EMP=sint'))
def riesgo(A,B,para):                    # P(la falsa llega alguna vez a su frontera), exacta, sin reposición
    M={(0,0):1.0}; mal=0.0
    for n in range(A+B):
        X={}
        for (a,b),p in M.items():
            r=A+B-n
            for na,nb,q in ((a+1,b,(A-a)/r),(a,b+1,(B-b)/r)):
                if q>0:
                    if para(na,nb): mal+=p*q
                    else: X[na,nb]=X.get((na,nb),0)+p*q
        M=X
    return mal
def peor(para): return max((riesgo(A,B,para),A,B) for B in range(1,N) for A in range(1,min(B,N-B)+1))
cand=sorted({round((a-b)/math.sqrt(a+b)-1e-9,9) for a in range(1,41) for b in range(0,41-a) if a>b})
cand=[c for c in cand if 1.8<c<3.2]; lo,hi=0,len(cand)-1
while lo<hi:
    q=(lo+hi)//2; ok=riesgo(20,20,lambda a,b:a-b>=cand[q]*math.sqrt(a+b))<=.01
    lo,hi=(lo,q) if ok else (q+1,hi)
be=cand[lo]; clip=lambda a,b:a-b>=be*math.sqrt(a+b)
res={'beta':be,'peor clip (riesgo,A,B)':peor(clip),'peor margen 10':peor(lambda a,b:a-b>=10),'riesgo margen 9':riesgo(20,20,lambda a,b:a-b>=9)}
n=np.arange(1,N+1)
def rclip(a,b): r=(a-b>=be*np.sqrt(a+b))|(a-b>N-n); r[:,-1]=True; return r
for g,x in {'MEZCLA':mezcla(4000),'facil':sint('facil',2000),'media':sint('media',2000),'dificil':sint('dificil',2000),'empate':EMP}.items():
    for w in (1,10):
        b=corre(*x,regla('todo'),w)[0]; c=corre(*x,rclip,w); m=corre(*x,regla('margen',10),w); e=corre(*x,regla('exacta'),w); s=rng.integers(0,len(b),(500,len(b))); q=m[0][s].sum(1)/c[0][s].sum(1)
        res[f'{g} w={w}']={'clip':c[0].sum()/b.sum(),'margen10':m[0].sum()/b.sum(),'exacta':e[0].sum()/b.sum(),'fallo clip':c[1].mean(),'fallo margen':m[1].mean(),'margen/clip':[m[0].sum()/c[0].sum(),*np.quantile(q,[.025,.975])]}
res['segundos']=time.time()-t0; json.dump(res,open('rival.json','w'),indent=0,default=float)
for a,b in res.items(): print(a,json.dumps(b,default=float))
