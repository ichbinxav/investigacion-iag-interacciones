"""H118 LAB: agenda frente a azar justo, certificados con programación entera, sensores. Uso: programa CARPETA_LAB SALIDA"""
import sys,json,os,random,statistics as st,gzip
from itertools import combinations
from collections import Counter
L=sys.argv[1];sal=os.path.abspath(sys.argv[2]);os.chdir(L);sys.path.insert(0,L)
import numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds,linprog
import agenda
from robust import plan
res={}
pool=agenda.design();prog=agenda.grammar(pool);old={(k,i):agenda.ask(k,x) for k in agenda.meters for i,x in enumerate(pool)}
def azar(seed,justo):
    rng=random.Random(seed);n=0
    for k in agenda.meters:
        ids=range(len(prog));pend=list(range(len(pool)))
        while len(ids)>1:
            c=[i for i in pend if not justo or len({prog[j][1][i] for j in ids})>1]
            i=rng.choice(c);pend.remove(i);n+=1;ids=[j for j in ids if prog[j][1][i]==old[k,i]]
    return n
for nm,j in (('azar_publicado',False),('azar_solo_casos_utiles',True)):
    v=[azar(s,j) for s in range(9118000,9118400)];res[nm]=dict(mediana=st.median(v),media=round(st.mean(v),2),min=min(v),max=max(v),p025=float(np.percentile(v,2.5)),p975=float(np.percentile(v,97.5)),igual_o_mejor_que_6=sum(x<=6 for x in v),de=400)
    print(nm,res[nm],flush=True)
# mínimo posible: ¿bastan menos consultas? menor conjunto de casos que deja solo la ley verdadera (a posteriori)
for k in agenda.meters:
    y=[old[k,i] for i in range(len(pool))]
    fallos=[frozenset(i for i in range(len(pool)) if v[i]!=y[i]) for _,v in prog];fallos=[f for f in fallos if f]
    res['minimo_posterior_'+k]=next(n for n in range(1,8) if any(all(f&set(c) for f in fallos) for c in combinations(range(len(pool)),n)))
print({k:v for k,v in res.items() if k.startswith('min')})
# certificados
rows=[json.loads(x) for x in gzip.open('pruebas.jsonl.gz','rt')]
rng=random.Random(9118001);sel=[r for r in rows if r[0]<5]+rng.sample([r for r in rows if r[0]==5],600);n=mal=mr=0
for m,a,c in sel:
    A=np.array([[s>>i&1 for s in a] for i in range(m)],float);o=np.ones(len(a))
    rho=linprog(o,A_ub=-A,b_ub=-np.ones(m)).fun;mr+=abs(rho-c[1]/c[2])>1e-7
    for r in range(1,7):
        x=milp(o,constraints=LinearConstraint(A,lb=r),integrality=o,bounds=Bounds(0,np.inf));n+=1;mal+=round(x.fun)!=-(-r*c[1]//c[2])
res['certificados']=dict(familias=len(sel),costes=n,distintos=mal,rho_distintos=int(mr));print(res['certificados'],flush=True)
# sensores: bits y fallos nuevos, 4 canales por parejas, hasta 3 fallos
import types
sys.modules['real.run']=types.SimpleNamespace(data=None)   # no hacen falta las imágenes
import coste as K
from sintesis import compile_vm
vm=compile_vm(json.load(open('maquina.json'))['maquina']);p4=plan(4,K.A,4);p7=plan(4,K.A,7)
def puro(read):return K.exact([],read)
pol={'fijo':lambda r:K.by_vote(p7,r,False),'mayoria':lambda r:K.by_vote(p7,r,True),'reponer':lambda r:vm(4,p4,3,r,defer=False),'aplazar':lambda r:vm(4,p4,3,r,defer=True),'mundos':lambda r:K.exact(p4,r),'mundos_sin_plan':puro}
tot={k:[] for k in pol};err=Counter();rng=random.Random(9118002)
for _ in range(4000):
    x=rng.randrange(16);fa={k:rng.randint(1,15) for k in rng.sample(range(11),rng.randrange(4))}
    for k,f in pol.items():
        t=0
        def read(s):
            global t
            e=fa.get(t,0);t+=1
            return (x^e)&s
        err[k]+=f(read)!=x;tot[k].append(t)
g=np.random.default_rng(1)
res['sensores']={k:dict(media=round(st.mean(v),3),max=max(v),errores=err[k]) for k,v in tot.items()}
d=np.array(tot['aplazar'])-np.array(tot['mundos']);b=d[g.integers(0,4000,(4000,4000))].mean(1)
res['aplazar_menos_mundos']=[round(float(z),3) for z in (d.mean(),*np.percentile(b,[2.5,97.5]))]
print(json.dumps(res['sensores']),res['aplazar_menos_mundos']);json.dump(res,open(sal,'w'),indent=1)
