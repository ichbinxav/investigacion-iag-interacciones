"""lazy_symbolic con suma exacta (fsum, parecida a la de Python 3.12) frente a lo publicado."""
import sys,json,math
sys.path.insert(0,sys.argv[1]);import experiment as E
def ent(self,b,x):
    n=b.bit_count();return math.log2(n)-math.fsum(k*math.log2(k) for _,v in self.parts(b,x) if (k:=v.bit_count()))/n
E.Domain.entropy=ent
for A,f,s0 in ((8,'final_dense.json',810000),(24,'final_sparse.json',820000)):
    pub={(r['q'],r['seed']):r['data_entries'] for r in json.load(open(sys.argv[1]+'/'+f))['rows'] if r['mode']=='lazy_symbolic'};ok=0;t=0
    for q,n in ((2,5),(3,4)):
        d=E.Domain(q,n,A)
        for s in range(s0,s0+80):
            w=E.World(d,s);g=E.Agent(d,'lazy_symbolic',0)
            for x,p in w.train:g.task(lambda a,z:w.f[a][z],x,p)
            ok+=len(g.log)==pub[q,s];t+=1
    print(f,'coinciden',ok,'de',t)
