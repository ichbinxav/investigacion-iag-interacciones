import sysconfig,glob,os,re,json,random,hashlib,time
from collections import defaultdict,Counter
import numpy as np
t0=time.time(); K=16; D=.02; RHO=[.25,1,4,16,64]
root=sysconfig.get_paths()['stdlib']
fs=[f for f in glob.glob(root+'/*.py')+glob.glob(root+'/[a-z]*/*.py') if not re.search('site-packages|/test|idlelib|encodings|lib2to3|pydoc_data',f) and os.path.getsize(f)>6000]
fs.sort(key=lambda f:hashlib.md5(os.path.relpath(f,root).encode()).hexdigest())
tok=re.compile(r'\n[ ]*|\w+|[^\w\s]| +')
def lee(f,n): return tok.findall(open(f,errors='ignore').read())[:n]
ex,aj,tr=fs[:40],fs[40:70],fs[70:]
C=[defaultdict(Counter) for _ in range(5)]; n=0
for f in tr:
    x=lee(f,8000); n+=len(x)
    for i in range(len(x)):
        for o in range(1,5):
            if i>=o: C[o][tuple(x[i-o:i])][x[i]]+=1
    if n>450000: break
print('tokens borrador',n,len(tr),round(time.time()-t0,1),flush=True)
T=[{c:(m[0][0],m[0][1],s) for c,v in C[o].items() for m in [v.most_common(1)] for s in [sum(v.values())]} for o in range(5)]; del C
def sig(h):
    for o in (4,3,2,1):
        r=T[o].get(tuple(h[-o:]))
        if r: return r[0],(o,min(int(np.log2(r[2])),6),int(5*r[1]/r[2])),r[1]/r[2]
    return '',(0,0,0),0.
def prepara(f):
    # por posición: aceptados, celdas y confianzas del borrador completo; tras un error sigue con SU contexto
    x=lee(f,1300); R=[]
    for i in range(4,len(x)-K-1):
        h=x[i-4:i]; a=0; ok=True; ce=[]; co=[]
        for j in range(K):
            w,c,p=sig(h); ce.append(c); co.append(p)
            if ok and w==x[i+j]: a+=1
            else: ok=False
            h=h[1:]+[w]
        R.append((a,ce,co))
    return R
A=[prepara(f) for f in aj]; print('ajuste listo',round(time.time()-t0,1),flush=True)
# calibración: primera propuesta, contexto verdadero
g=defaultdict(lambda:[0,0])
for R in A:
    for a,ce,co in R: g[ce[0]][0]+=a>0; g[ce[0]][1]+=1
base=sum(v[0] for v in g.values())/sum(v[1] for v in g.values())
cal=lambda c:(g[c][0]+5*base)/(g[c][1]+5) if c in g else base
def tabla(L):
    o=[]
    for R in L:
        a=np.array([r[0] for r in R]); q=np.array([[cal(c) for c in r[1]] for r in R]); o.append((a,np.cumprod(q,1),np.array([r[2] for r in R])))
    return o
def largo(t,pol,v):  # k por posición y propuestas dibujadas
    a,S,co=t; N=len(a)
    if pol=='fija': k=np.full(N,v); return k,k
    if pol=='oraculo': return a,a
    m=(co>=v[0])&(np.arange(K)<v[1]) if pol=='umbral' else S>v
    k=np.cumprod(m,1).sum(1); return k,np.minimum(k+1,K)   # la que hace parar también se dibujó
def corre(L,pol,v):  # por archivo: rondas, verificados, dibujados, emitidos
    o=[]
    for t in L:
        k,d=largo(t,pol,v); a=np.minimum(t[0],k).tolist(); k=k.tolist(); d=d.tolist(); i=r=V=Q=e=0
        while i<len(a): r+=1;V+=k[i]+1;Q+=d[i];e+=a[i]+1;i+=a[i]+1
        o.append((r,V,Q,e))
    return np.array(o,float)
def coste(M,rho): s=M.sum(0); return (rho*s[0]+s[1]+D*s[2])/s[3]
TA=tabla(A)
pols={'fija':list(range(K+1)),'umbral':[(u,m) for u in (.2,.3,.4,.5,.6,.7,.8,.9) for m in (2,4,8,16)],'propia':[.01,.02,.04,.07,.1,.15,.2,.25,.3,.4,.5,.6,.7,.8,.9]}
MA={p:{v:corre(TA,p,v) for v in vs} for p,vs in pols.items()}
eleg={}
for rho in RHO:
    eleg[rho]={p:min(vs,key=lambda v:coste(MA[p][v],rho)) for p,vs in pols.items()}
    lam=1+rho   # regla teórica por punto fijo: umbral = 1/lambda
    for _ in range(4): lam=min(1+rho,coste(corre(TA,'propia',1/lam),rho))
    eleg[rho]['teorica']=1/lam
print('elegido',eleg,round(time.time()-t0,1),flush=True)
TE=tabla([prepara(f) for f in ex]); rg=np.random.default_rng(0); out=[]
for rho in RHO:
    M={p:corre(TE,'propia' if p=='teorica' else p,v) for p,v in eleg[rho].items()}; M['oraculo']=corre(TE,'oraculo',0)
    r={'rho':rho,'sin':1+rho,'techo_ahorro':rho/(1+rho),**{p:round(float(coste(m,rho)),4) for p,m in M.items()},'elegido':{p:str(v) for p,v in eleg[rho].items()}}
    ix=rg.integers(0,len(TE),(1000,len(TE)))
    for riv in ('fija','umbral'):
        b=[coste(M['teorica'][j],rho)/coste(M[riv][j],rho) for j in ix]
        r['teorica/'+riv]=[round(float(z),4) for z in (coste(M['teorica'],rho)/coste(M[riv],rho),*np.quantile(b,[.025,.975]))]
        pf=[coste(M['teorica'][[j]],rho)/coste(M[riv][[j]],rho) for j in range(len(TE))]
        r['archivos_pierde_'+riv]=int(sum(z>1 for z in pf)); r['peor_'+riv]=round(float(max(pf)),3)
    out.append(r); print(json.dumps(r),flush=True); json.dump(out,open('resultado.json','w'),indent=1)
# contraste con julios publicados (arXiv 2610.40287): E(B)=a/B+b con dos puntos; techo=(a/64)/E(64)
P={'gemma-4-31B':(12.65,.521,.254),'Qwen3-Coder-30B-A3B':(1.60,.192,.104),'gemma-4-26B-A4B':(1.95,.150,.097),'JoyAI-Flash':(1.37,.182,.121),'gemma-4-12B':(4.92,.134,.098),'Qwen3-8B':(3.10,.081,.063),'Qwen3-14B':(5.64,.136,.110),'Qwen3-4B':(1.77,.052,.042),'GLM-4.7-Flash':(2.12,.180,.153)}
for m,(e1,e64,s) in P.items():
    b=(64*e64-e1)/63; t=1-b/e64; print(f'{m:22s} b={b:.4f} techo={t:.2f} observado={1-s/e64:.2f} {"INCUMPLE" if 1-s/e64>t else "ok"}')
print('segundos',round(time.time()-t0,1))
