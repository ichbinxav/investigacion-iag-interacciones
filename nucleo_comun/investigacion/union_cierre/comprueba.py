import os,sys,json,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); NC=os.path.dirname(os.path.dirname(AQ)); sys.dont_write_bytecode=True; sys.path.insert(0,NC)
from scipy.stats import beta,binom,hypergeom
f=open(AQ+'/salida.txt','w')
def di(*a): s=' '.join(map(str,a)); print(s,flush=True); f.write(s+'\n'); f.flush()
rng=np.random.default_rng(5); U=AQ+'/../union_contexto/'
z=np.load(NC+'/../precision_certificada/margen_K64.npz'); di('margen_K64',{k:z[k].shape for k in z.files})
# 1. coste: T2 con c fallos permitidos, cota inferior, interaccion exacta, escalon medio
cp=lambda c,n,d:beta.ppf(1-d,c+1,n-c)
def nmin(c,e,d=.05):
    lo,hi=c+1,10**8
    while lo<hi:
        m=(lo+hi)//2
        if cp(c,m,d)<=e: hi=m
        else: lo=m+1
    return lo
for e in(.02,.01,.005): di('T2 casos con c=0,1,3,10 fallos, umbral',e,[nmin(c,e) for c in(0,1,3,10)],'necesarios (beta=.05)',round(np.log(.95/.05)/-np.log(1-e),1))
mal=0
for _ in range(2000):
    c=rng.random(3)*10;a=rng.random(3)*2;b=rng.random(3)*2;S=lambda g:c.sum()-(c*g).sum()
    mal+=abs(S(a*b)-S(a)-S(b)+(c*(1-a)*(1-b)).sum())>1e-9
di('identidad de interaccion, fallos de 2000:',mal)
u=79.5;M=np.arange(0,u,.01); di('escalon medio',np.mean(np.floor((M+37.4)/u)-np.floor(M/u)),37.4/u)
s_I=(1.3417267857-1.0037413589)/1000; di('I frente a filtro: preguntas para 5000 USD',5000/s_I,'frente a todo',5000/((2.553-1.0037)/1000))
# 2. contexto
import banco as B,nucleo as N
os.chdir(NC)
def carga(r,o='aprendido'):
    L=[np.load(U+f'curvas_{r}_{g}.npz') for g in range(4)];c=lambda k:np.concatenate([l[k] for l in L]);G,F,Q=c(o+'_G'),c(o+'_F'),c(o+'_Q').copy();Q[G>=G[:,-1:]-1e-9]=-1;return G,F,Q,c('D')
def cur(G,F,Q,us):
    i=np.arange(len(G));x=[(Q<=u).argmax(1) for u in us];return np.array([G[i,t] for t in x]),np.array([F[i,t] for t in x]).astype(float)
us=np.geomspace(3e-4,.5,120);T={};C=0
for r in('R0','R2'):
    G,F,Q,D=carga(r);T[r]=cur(G,F,Q,us);C=G[:,-1].mean();n=len(D)
ad=B.app('documentos');G=np.zeros((n,11));F=G.copy();Q=G.copy()
for r,i in enumerate(D):
    m=N.Nodo(ad,ad.inicio(int(i)),0,0.);t=0
    while m.acc:G[r,t],F[r,t],Q[r,t]=m.g,m.f,m.x[5];m=m.hijo(ad,'enlace');t+=1
    G[r,t:]=m.g;F[r,t:]=0;Q[r,t:]=-1
T['riv']=cur(G,F,Q,np.linspace(.01,1.5,150));hot=~np.array([ad.R[i]['id'].startswith('wiki') for i in D]);todo=G[:,-1]
def elige(k,I,a=.02):
    fl=T[k][1][:,I].sum(1);m=len(I);ok=cp(fl,m,.05)<=a;return (len(ok) if ok.all() else int((~ok).argmax()))-1
def ap(k,j,I): return (T[k][0][j][I],T[k][1][j][I]) if j>=0 else (todo[I],np.zeros(len(I)))
for x in(4,8,12,16,20,22):
    m=[T[k][0][T[k][1].sum(1)<=x].mean(1).min() for k in('R0','R2')];di('fallos<=',x,'estricto',round(m[0],1),'todo a la vista',round(m[1],1),'rho de cambio',round((m[0]-m[1])/(C-m[0]),3))
for V in(0,1e3,1e4,3e4): di('V=',V,'rho estricto(600;1,29%)/historico(494;0,51%)',round((599.8-493.9+V*(.0129-8/1573))/(C-599.8),3))
r=[]
for _ in range(1000):
    b=rng.integers(n,size=n);o=np.setdiff1d(np.arange(n),b);r.append(ap('R0',elige('R0',b),o)[0].mean()/ap('riv',elige('riv',b),o)[0].mean())
di('razon estricto/regla, remuestreo con umbral reelegido, IC95',np.quantile(r,[.025,.5,.975]).round(3))
di('P(mitad de prueba >2%) si el total es de k fallos fijos:',{k:round(hypergeom.sf(int(.02*787),n,k,787),3) for k in(20,22,24,26)})
di('HotpotQA 18/574: p para H0 riesgo<=2%',round(binom.sf(17,574,.02),4))
for k in('riv','R0','R2'):
    w=[];v=[]
    for _ in range(200):
        p=rng.permutation(n);a,t=p[:n//2],p[n//2:];g=np.zeros(n);h=np.zeros(n)
        for q in(hot,~hot): A,P=a[q[a]],t[q[t]];g[P],h[P]=ap(k,elige(k,A),P)
        w.append((g[t].mean(),h[t].mean(),g[t][hot[t]].mean(),h[t][hot[t]].mean(),h[t][~hot[t]].mean()))
        j=elige(k,a);x=ap(k,j,t);v.append((x[0].mean(),x[1].mean(),x[1][hot[t]].mean()))
    di(k,'umbral POR PROCEDENCIA: coste, fallos, coste Hotpot, fallos Hotpot, fallos 2Wiki',np.mean(w,0).round(4),'| umbral comun: coste, fallos, fallos Hotpot',np.mean(v,0).round(4))
