"""E1: H98 con la verdad fuera del catalogo. Uso: python e1.py RUTA_H91 SALIDA MUNDOS DOMINIO(0|1)"""
import sys,json,random,time
sys.path.insert(0,sys.argv[1])
import numpy as np
from sequence import Domain,compile_index,library,gen_world
K=(0,1,2,4,8,16,32);BASE=7310000
class Cat:
    def __init__(s,index,pref=None):
        s.keys=list(index);s.N=len(s.keys[0]);s.memo={}
        s.M=np.frombuffer(b''.join(s.keys),dtype=np.uint8).reshape(-1,s.N)
        s.P=None if pref is None else np.array([k in pref for k in s.keys])
        s.div=np.argsort([-len(np.unique(s.M[:,x])) for x in range(s.N)],kind='stable')
    def score(s,block):
        off=np.arange(s.N)*s.N;c=np.zeros(s.N*s.N,dtype=np.int64)
        for a in range(0,len(block),20000):c+=np.bincount((block[a:a+20000]+off).ravel(),minlength=s.N*s.N)
        c=c.reshape(s.N,s.N);return (c*c).sum(1)
    def acquire(s,sig,mode,rng):
        rows=np.arange(len(s.M));hist=()
        while len(rows)>1:
            if mode=='cold' and hist in s.memo:x=s.memo[hist]
            else:
                b=s.M[rows];ch=b
                if mode=='challenge':
                    sub=b[s.P[rows]]
                    if len(sub):ch=sub
                if len(ch)==1:x=int(np.argmin(np.sum(b==ch[0],axis=0)))
                elif mode=='random':x=rng.choice(np.flatnonzero(np.any(b!=b[0],axis=0)).tolist())
                else:x=int(np.argmin(s.score(ch)))
                if mode=='cold' and len(rows)>3000:s.memo[hist]=x
            y=sig[x];hist+=((x,y),);rows=rows[s.M[rows,x]==y]
        return (s.keys[rows[0]] if len(rows) else None),hist
def main():
    W=int(sys.argv[3]);dom=int(sys.argv[4]);out=[]
    q,L,kind=[(3,4,'list'),(2,6,'bits')][dom]
    d=Domain(q,L,kind);d.prepare()
    acq,_,_=compile_index(d,d.base,350000);cold,_,_=compile_index(d,d.base,5000);big=Cat(acq)
    for i in range(W):
        seed=BASE+i
        try:train,tests,motifs,rej=gen_world(d,acq,seed,24,30)
        except ValueError:seed+=1000000;train,tests,motifs,rej=gen_world(d,acq,seed,24,30)
        mac=library(d,[acq[s] for s in train],8,'invented',seed);mem,_,_=compile_index(d,d.base+mac,5000)
        union=cold.copy();union.update(mem);cat=Cat(union,mem);rng=random.Random(seed+100)
        for reg,tasks in tests.items():
            for j,(sig,truth) in enumerate(rng.sample(tasks,min(8,len(tasks)))):
                rec=dict(kind=kind,seed=seed,reg=reg,inu=sig in union,inbig=sig in acq,N=len(sig),m={})
                for name,c,mode in [('cold',cat,'cold'),('challenge',cat,'challenge'),('random',cat,'random'),('grande',big,'cold')]:
                    pred,h=c.acquire(sig,mode,random.Random(seed+j))
                    r=dict(q=len(h),abst=pred is None,ok=pred==sig)
                    if pred is not None:
                        done={x for x,_ in h};left=[x for x in range(len(sig)) if x not in done]
                        o=left[:];random.Random(seed+977+j).shuffle(o);r['dif']=sum(pred[x]!=sig[x] for x in left);r['resto']=len(left)
                        dv=[int(x) for x in c.div if x not in done]
                        for nm,order in (('azar',o),('div',dv),('indice',left)):
                            r[nm]=next((t+1 for t,x in enumerate(order) if pred[x]!=sig[x]),None)
                    rec['m'][name]=r
                out.append(rec)
    json.dump(out,open(sys.argv[2],'w'))
main()
