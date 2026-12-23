import json,random,itertools,numpy as np
from coste import *
S="../../../agentes/coste_total/resultados/"
R=json.load(open(S+"resultados.json"));out={}
def p(k,v): out[k]=v; print(k,v,flush=True); json.dump(out,open("resultados.json","w"),indent=1,ensure_ascii=False,default=float)
cc={(d['politica'],d['n']):d for d in R['contra_completo']}
print(sorted(cc))
E=cc['E',3205]; s=(E['coste_rival_1000']-E['coste_1000'])/1000
p("E coste reproducido",[1000*variable(E['ent'],E['sal'],R['supuestos']['cpu_E_s']),E['coste_1000'],s])
e3=cc['E',350]; riv={}
for (k,n),d in cc.items():
    if n==350: riv[k]=(d['coste_1000'],d['aciertos'],d['ent'],d['sal'])
p("politicas350",riv)
sp=(riv['prior'][0]-riv['E'][0])/1000
for nom,x in(("vs completo",s),("vs filtro documentos",sp)):
    p("T1 "+nom,dict(ahorro=x,N_5000=volumen(5000,x)))
    for V in(.01,.03,.1,1.): p(f"T2 {nom} V={V}",[certificado(x,V,.05), certificado(x,V,.05,D0=5000)])
rho=E['ent']/E['ent_rival']
for w,r in((1.25,.025),(1.25,.05),(1.25,.1),(1,.1),(1,.25),(1,.5)): p(f"T4 q* {w}/{r}",q_empate(rho,w,r))
p("T4 union maxima",{q:q/(1.25+(q-1)*.1) for q in(2,3,4,5,10,20)})
# T3 votos (en votos)
for lam in(1e-6,1e-5,1e-4):
  for V in(10,100,1000):
    p(f"T3 votos lam={lam} V={V}",[auditoria(lam,180,(.0344-.0041)*V,a) for a in(48.,23.9)])
# tiempos en CPU, minimos cuadrados con intervalos por remuestreo de preguntas
F=[json.loads(l) for f in("full","E","recorte") for l in open(S+f"cpu_{f}.jsonl")]
A=np.array([[1,f['input'],f['output']] for f in F],float);y=np.array([f['cpu'] for f in F])
ids=np.array([f['id'] for f in F]);u=sorted(set(ids));g=[np.where(ids==i)[0] for i in u]
b=np.linalg.lstsq(A,y,rcond=None)[0];rng=np.random.default_rng(20261223);B=[]
for _ in range(2000):
    ix=np.concatenate([g[i] for i in rng.integers(len(u),size=len(u))]);B.append(np.linalg.lstsq(A[ix],y[ix],rcond=None)[0])
B=np.array(B);p("tiempo cpu = c0+a*ent+b*sal",[b.tolist(),np.percentile(B,[2.5,97.5],axis=0).tolist(),"b/a",b[2]/b[1],np.percentile(B[:,2]/B[:,1],[2.5,97.5]).tolist(),"R2",1-((y-A@b)**2).sum()/((y-y.mean())**2).sum()])
tf=b@[1,E['ent_rival'],E['sal_rival']];te=b@[1,E['ent'],E['sal']];p("ahorro CPU previsto con medias 3205",[tf,te,1-te/tf])
fe={f['id']:f for f in F[26:176]};pr=[(f['cpu'],fe[f['id']]['cpu']) for f in F[:26]];p("ahorro CPU medido 26",1-sum(x[1] for x in pr)/sum(x[0] for x in pr))
# T5 memoria: medido 5704/6709 y 4966/5971 MB con 1.024 posiciones
kv=(6709-5704)/15;fijo={"FP16":5704-kv,"WL27":4966-kv,"4 bits":4882-kv};fijo["Q5_K (ded.)"]=fijo["WL27"]+8.5;fijo["WL28 (ded.)"]=fijo["Q5_K (ded.)"]-37.4
p("MB por conversacion de 1024",kv)
Lf=(E['ent_rival']+32)/1024*kv;Le=(E['ent']+32)/1024*kv
for M in(6000,8000,12000,24000):
    p(f"T5 M={M}",{k:[capacidad(M*.9,W,Lf),capacidad(M*.9,W,Le),round((M*.9-W)/Lf,2)] for k,W in fijo.items()})
# comprobaciones
rd=random.Random(1);mal=0;m=0
for _ in range(3000):
    J,I=rd.randint(1,4),rd.randint(2,4);c=[rd.random() for _ in range(J)];f=[[rd.random() for _ in range(J)] for _ in range(I)]
    def C(X): return sum(c[j]*np.prod([f[i][j] for i in X]) for j in range(J))
    for i in range(I):
        ot=[k for k in range(I) if k!=i]
        for k in ot:
            T=[t for t in ot if t!=k];m+=1;mal+=C(T)-C(T+[i])<C(T+[k])-C(T+[k,i])-1e-12
p("T6 submodular: casos, fallos",[m,int(mal)])
mal=0
for _ in range(300):
    lam,n,L,a=10**rd.uniform(-6,-3),rd.uniform(5,500),10**rd.uniform(-2,1),rd.uniform(1,50)
    al,c=auditoria(lam,n,L,a);gr=min(x*a+lam*n*L/x for x in np.geomspace(1e-6,1,4000));mal+=c>gr*(1+1e-9)
p("T3 minimo: fallos de 300",mal)
mal=0
for _ in range(300):
    s_,V,a,D0=10**rd.uniform(-4,-2),10**rd.uniform(-1,1),rd.uniform(.01,1),rd.choice([0,10**rd.uniform(1,4)])
    k=log(20);h=lambda t:(D0+a*k*V/(t*s_))/((1-t)*s_);t=certificado(s_,V,a,D0=D0)['theta'];mal+=h(t)>min(h(x) for x in np.linspace(.001,.999,2000))*(1+1e-9)
p("T2 minimo: fallos de 300",mal)
