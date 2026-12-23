import sys,json,math,time,collections,itertools; import numpy as np
sys.dont_write_bytecode=True; t0=time.time(); out={}
def g(k,v): out[k]=v; json.dump(out,open('comprueba.json','w'),indent=1,default=float,ensure_ascii=False); print(k,v,flush=True)
# 1 SVM
from sklearn.svm import SVC
X=np.array([[1,1,0],[1,-1,0],[-1,0,1],[-1,0,-1],[0,0,0.]]); y=np.array([1,1,-1,-1,1])
f=lambda i:SVC(kernel='linear',C=.5,tol=1e-10).fit(X[i],y[i])
a,b=f(range(5)),f(range(4)); g('svm',dict(alfa_completo=np.abs(a.dual_coef_[0]).tolist(),soporte=a.support_.tolist(),w=a.coef_[0].tolist(),b=a.intercept_[0],w_sin_i=b.coef_[0].tolist(),b_sin_i=b.intercept_[0],rango_margen=int(np.linalg.matrix_rank(np.c_[X[:4],np.ones(4)]))))
# 2 votacion, riesgo exacto por parejas
from scipy.stats import beta
N=40
def riesgo(A,B,P):
    W=[[0]*(B+1) for _ in range(A+1)]; W[0][0]=1; mal=0
    for i in range(A+1):
        for j in range(B+1):
            if i+j==0: continue
            w=(W[i-1][j] if i else 0)+(W[i][j-1] if j else 0)
            if P[i,j]: mal+=w*math.comb(A+B-i-j,A-i)
            else: W[i][j]=w
    return mal/math.comb(A+B,A)
ii,jj=np.meshgrid(range(41),range(41),indexing='ij'); sf=beta.sf(.5,ii+1,jj+1)
be=json.load(open('../ia_inferencia/rival.json'))['beta']
Ps={'clip':ii-jj>=be*np.sqrt(ii+jj),'margen10':ii-jj>=10,'ac95':sf>=.95,'ac99':sf>=.99}
pares=[(A,B) for B in range(1,40) for A in range(1,min(B,40-B)+1)]
u=np.unique(sf[(sf>.985)&(sf<.9999)&(ii+jj<=40)]); lo,hi=0,len(u)-1
while lo<hi:
    q=(lo+hi)//2
    if riesgo(20,20,sf>=u[q]-1e-12)<=.01: hi=q
    else: lo=q+1
Ps['ac_calibrada']=sf>=u[lo]-1e-12
for k,P in Ps.items():
    P=P&(ii>jj); r={(A,B):riesgo(A,B,P) for A,B in pares}; s=max((v,)+p for p,v in r.items() if p[0]<p[1]); g('voto_'+k,dict(empate_20_20=r[20,20],peor_con_ganadora_unica=s))
g('ac_umbral',float(u[lo]))
# votos medios hasta parar, mezcla propia de dos respuestas (sin longitudes)
rng=np.random.default_rng(4); p=np.r_[rng.beta(9,1.2,2400),rng.beta(6,4,1200),rng.uniform(.5,.55,400)]; v=rng.random((4000,40))<p[:,None]; c=v.cumsum(1); n=np.arange(1,41); a_=np.maximum(c,n-c); b_=n-a_
def para(P,emp=0): z=(P[a_,b_]&(a_>b_))|(a_-b_>N-n-emp); z[:,-1]=True; return z.argmax(1)+1
g('votos_medios',{k:para(P).mean()/40 for k,P in Ps.items()}|{'exacta':para(Ps['clip']&False).mean()/40,'exacta_acepta_coganadora':para(Ps['clip']&False,1).mean()/40})
# 3 evaluaciones
sys.path.insert(0,'../ia_entrenamiento'); import prueba_a as pa; from scipy.stats import binom
z=np.load('../ia_entrenamiento/aciertos_a.npz'); M0=z['A']
def seq(M,met,rng):
    N=M.shape[1]; lid=M[0]; co=N; mal=0; f=1.-lid; v=np.ones(N)
    for c in M[1:]:
        az=rng.random(N); h=np.lexsort((az,-(f+.5)/(v+1))); o=h if met in('historia','historia+signos') else np.argsort(az)
        n,ok=pa.corta(lid,c,o)
        if 'signos' in met:
            m,k=pa.signos(lid,c,o)
            if not k and m<n: n,ok=m,k
        mal+=ok!=(c.sum()>lid.sum()); co+=n; f[o[:n]]+=~c[o[:n]]; v[o[:n]]+=1
        if ok: lid=c
    return co/(len(M)*N),mal
for met in('azar','signos+corte','historia','historia+signos'):
    r=np.array([seq(M0[q.permutation(len(M0))],met,q) for q in map(np.random.default_rng,range(30))]); g('eval_'+met,dict(coste=r[:,0].mean(),malas=int(r[:,1].sum())))
t=M0.sum(1); g('eval_datos',dict(modelos=len(t),pares_distintos=len(t)*(len(t)-1)//2,mejor=int(t.max()),segundo=int(np.sort(t)[-2])))
# 4 bases de datos
O=json.load(open('../bases_datos/examen_casos.json')); G=collections.defaultdict(list); E='E_gan' if 'E_gan' in O[0] else 'E_mix'
for f_ in O: G[f_['orden'],f_['nb']].append(f_)
T={k:{x:np.mean([f_[x]/f_['nb'] for f_ in L]) for x in('C','D',E,'minimo','F')} for k,L in G.items()}; m=lambda h:float(np.mean([h(t_) for t_ in T.values()]))
g('bd',dict(C=m(lambda t:t['C']),D=m(lambda t:t['D']),E=m(lambda t:t[E]),minimo=m(lambda t:t['minimo']),mejor_por_tabla=m(lambda t:min(t['C'],t['D'])),pierde=sum(f_[E]>min(f_['C'],f_['D']) for f_ in O),probado=float(np.mean([f_['lb']==f_[E] for f_ in O if f_[E]>0])),con_lecturas=sum(f_[E]>0 for f_ in O),n=len(O)))
g('segundos',time.time()-t0)
