"""E6: rival frio sin memoria, prefijos <=4 y sufijos <=3 instrucciones. python e6.py RUTA_H91 SALIDA MUNDOS dominio"""
import sys,json,time,collections
sys.path.insert(0,sys.argv[1])
import numpy as np
from sequence import Domain,compile_index,gen_world,library
from join import Join
def depth(d,D):
    lvl=[d.I];seen={d.I:()};work=0
    for _ in range(D):
        nx=[]
        for x in lvl:
            for a in range(len(d.base)):
                work+=1;y=x.translate(d.T[a])
                if y not in seen:seen[y]=seen[x]+(a,);nx.append(y)
        lvl=nx
    return seen,work
class Asim:
    """prefijos grandes P, sufijos pequenos con el Join del autor (Q). Filtro de prefijos por fibras, por bloques."""
    def __init__(s,P,Q,N):
        s.keys=list(P);s.codes=list(P.values());s.j=Join(Q,N);M=np.frombuffer(b''.join(s.keys),dtype=np.uint8).reshape(-1,N)
        s.rep=np.empty_like(M)
        for i in range(0,len(M),4000):
            b=M[i:i+4000];s.rep[i:i+4000]=np.argmax(b[:,:,None]==b[:,None,:],axis=2)
        s.P=P
    def solve(s,T0):
        if T0 in s.P:return s.P[T0]
        T=np.frombuffer(T0,dtype=np.uint8);j=s.j
        for i in np.flatnonzero((T[s.rep]==T).all(1)):
            b=j.mask;p=s.keys[i];r=s.rep[i]
            for m in sorted((j.inv[p[x]].get(T0[x],0) for x in np.unique(r).tolist()),key=int.bit_count):
                b&=m
                if not b:break
            if b:
                k=(b&-b).bit_length()-1;assert bytes(j.keys[k][z] for z in p)==T0;return s.codes[i]+j.codes[k]
        return None
def main():
    W=int(sys.argv[3]);q,L,kind=[(3,4,'list'),(2,6,'bits')][int(sys.argv[4])]
    d=Domain(q,L,kind);d.prepare();acq,wa,_=compile_index(d,d.base,350000)
    t=time.perf_counter();P,wp=depth(d,4);Q,wq=depth(d,3);J=Asim(P,Q,len(d.I));setup=time.perf_counter()-t
    b25,_,_=compile_index(d,d.base,2500);w5,_,_=compile_index(d,d.base,5000);WJ=Join(w5,len(d.I))
    meta=dict(kind=kind,prefijos=len(P),sufijos=len(Q),aplicaciones=wp,setup_s=setup);rows=[]
    for i in range(W):
        seed=7800000+i
        try:tr,te,mo,_=gen_world(d,acq,seed,24,30)
        except ValueError:seed+=1000000;tr,te,mo,_=gen_world(d,acq,seed,24,30)
        mac=library(d,[acq[s] for s in tr],8,'invented',seed);mem,_,_=compile_index(d,d.base+mac,2500);u=b25.copy();u.update(mem);UJ=Join(u,len(d.I))
        for reg,ts in te.items():
            r=dict(kind=kind,seed=seed,reg=reg,n=len(ts))
            for nm,f in (('bidir43',J.solve),('wide_cold',lambda s:WJ.solve(s)[0]),('wide_union',lambda s:UJ.solve(s)[0])):
                t=time.process_time();ok=0
                for sig,_ in ts:
                    c=f(sig)
                    if c is not None:assert d.signature(c)==sig;ok+=1
                r[nm]=ok;r[nm+'_ms']=1000*(time.process_time()-t)/len(ts)
            rows.append(r)
    json.dump(dict(meta=meta,rows=rows),open(sys.argv[2],'w'));print(meta)
main()
