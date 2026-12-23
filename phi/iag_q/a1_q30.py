"""Q30: regla de voltear bits 'aprendida' frente a eliminacion gaussiana modulo 2, en las MISMAS instancias.
Uso: a1_q30.py semilla1 semilla2 ...   (30 = la original)"""
import numpy as np, json, sys, random, pathlib
from time import perf_counter as reloj
AQUI=pathlib.Path(__file__).resolve().parent
# ---- codigo original (iag_q30.py), sin cambiar la logica
def instances(rng,count):
    out=[]
    for _ in range(count):
        A=np.zeros((48,24),dtype=np.int16)
        for row in A: row[rng.choice(24,3,replace=False)]=1
        b=A@rng.integers(0,2,24)%2
        out.append((A,b,rng.integers(0,2,24)))
    return out
def uno(A,b,start,w):
    x=start.copy(); r=(A@x-b)%2; degree=A.sum(0); age=np.zeros(24)
    for t in range(150):
        if not r.any(): break
        bad=A.T@r; good=degree-bad
        j=np.argmax(w@np.array([bad,good,bad/(degree+1),age/(t+1)])); x[j]^=1; r^=A[:,j]; age+=1; age[j]=0
    return x,int(r.sum()),t+1
def run(data,w):
    S=[uno(*d,w) for d in data]
    return [sum(s[1]==0 for s in S),sum(s[2] for s in S)/len(data),float(np.mean([s[1] for s in S]))]
# ---- rivales
def gauss(A,b):
    """filas como enteros; devuelve (x, rango, sumas de filas) o None si es incompatible"""
    pot=1<<np.arange(24,dtype=np.int64); F=[int(v)|(int(c)<<24) for v,c in zip(A.astype(np.int64)@pot,b)]
    piv={}; ops=0
    for f in F:
        for p,g in piv.items():
            if f>>p&1: f^=g; ops+=1
        v=f&0xFFFFFF
        if not v:
            if f: return None
            continue
        p=(v&-v).bit_length()-1
        for q in piv:
            if piv[q]>>p&1: piv[q]^=f; ops+=1
        piv[p]=f
    x=np.zeros(24,dtype=np.int64)
    for p,g in piv.items(): x[p]=g>>24&1      # variables libres = 0
    return x,len(piv),ops
def walk(A,b,start,rr,p=.3):
    """busqueda local clasica (tipo WalkSAT): ecuacion rota al azar, mejor variable o variable al azar; 150 volteos"""
    x=start.copy(); r=(A@x-b)%2; N=[np.flatnonzero(f) for f in A]; mejor=int(r.sum())
    for t in range(150):
        rota=np.flatnonzero(r)
        if not len(rota): break
        v=N[rota[rr.integers(len(rota))]]
        j=v[rr.integers(3)] if rr.random()<p else v[np.argmin([np.count_nonzero(r^A[:,k]) for k in v])]
        x[j]^=1; r^=A[:,j]
    return int(r.sum())
def experimento(sem):
    rng=np.random.default_rng(sem); train=instances(rng,20); test=instances(rng,100); base=np.array([1.,-1.,0.,0.])
    cand=[base]+[rng.normal(size=4) for _ in range(40)]
    t=reloj(); M=[run(train,w) for w in cand]; apr=reloj()-t
    rk=sorted([(m,i) for i,m in enumerate(M)],key=lambda p:(-p[0][0],p[0][2],p[0][1])); w=cand[rk[0][1]]
    rr=np.random.default_rng(1000+sem)
    d=dict(semilla=sem,pesos=w.tolist(),entren=rk[0][0],volteos_entrenamiento=int(sum(m[1]*20 for m in M)),seg_entrenamiento=apr,
      base=run(test,base),elegida=run(test,w),a_mano=run(test,np.array([0,0,1.,.5])),walk=sum(walk(*i,rr)==0 for i in test))
    G=[gauss(A,b) for A,b,_ in test]
    d['gauss_resueltas']=sum(g is not None and not ((A@g[0]-b)%2).any() for g,(A,b,_) in zip(G,test))
    d['gauss_sumas_filas']=float(np.mean([g[2] for g in G])); d['rango_medio']=float(np.mean([g[1] for g in G])); d['solucion_unica']=sum(g[1]==24 for g in G)
    # tiempos intercalados, 5 vueltas
    T=[[],[]]
    for v in range(5):
        a=b_=0.
        for A,b,s in test:
            t=reloj(); uno(A,b,s,w); a+=reloj()-t
            t=reloj(); gauss(A,b); b_+=reloj()-t
        T[0].append(a*10); T[1].append(b_*10)   # ms por instancia
    d['ms_regla']=float(np.median(T[0])); d['ms_gauss']=float(np.median(T[1])); return d
f=AQUI/'salidas/a1_q30.json'; R=json.loads(f.read_text()) if f.exists() else {}
for s in map(int,sys.argv[1:]):
    d=experimento(s); R[str(s)]=d; print({k:(round(v,3) if isinstance(v,float) else v) for k,v in d.items() if k!='pesos'},flush=True)
    f.write_text(json.dumps(R,indent=1))
