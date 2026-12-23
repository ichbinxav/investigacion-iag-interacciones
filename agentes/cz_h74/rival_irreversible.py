"""Rivales de H70 (dominancia inversa). Uso: rival_irreversible.py CARPETA_SRC semilla n salida.json familias"""
import sys;sys.path.insert(0,sys.argv[1])
import random,time,collections,statistics,json,irreversible as I
bits=I.bits
class Big(I.World):  # rejilla 7x7 con paseos de 8-14 pasos
    def __init__(self,n,kind,seed):
        r=random.Random(seed);w=7;self.n=n;self.kind='grid49';self.f=[]
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:self.f.append([max(0,min(w-1,j%w+dx))+w*max(0,min(w-1,j//w+dy)) for j in range(n)])
        self.inv=[[I.masks(i for i,v in enumerate(a) if v==j) for j in range(n)] for a in self.f];self.fwd=[[1<<v for v in a] for a in self.f];self.tasks=[];seen=set()
        while len(self.tasks)<50:
            s=I.masks(r.sample(range(n),r.randint(2,6)));t=s
            for _ in range(r.randint(8,14)):t=self.forward(t,r.randrange(4))
            if s&~t==0 or (s,t) in seen:continue
            seen.add((s,t));self.tasks.append((s,t))
def fwd_gen(w,s,g,anti):   # BFS adelante, mira la meta al generar; anti: descarta superconjuntos de lo ya visto
    if s&~g==0:return (),0
    q=[(s,())];seen={s};ops=0;h=0;full=(1<<w.n)-1;idx=[0]*w.n
    def add(y,i):
        for j in bits(full&~y):idx[j]|=1<<i     # idx[j]: conjuntos vistos que NO contienen j
    if anti:add(s,0)
    while h<len(q):
        x,p=q[h];h+=1
        for a in range(len(w.f)):
            y=w.forward(x,a);ops+=1
            if y in seen:continue
            if y&~g==0:return p+(a,),ops
            if anti:
                c=(1<<len(q))-1
                for j in bits(full&~y):
                    c&=idx[j]
                    if not c:break
                if c:continue                   # algun X visto con X subconjunto de y
                add(y,len(q))
            seen.add(y);q.append((y,p+(a,)))
    raise ValueError
def bidi(w,s,g,anti):
    if s&~g==0:return (),0
    F=[(s,())];B=[(g,())];sf={s};sb={g};af=[s];ab=[g];ops=0
    while F and B:
        if len(F)<=len(B):
            N=[]
            for x,p in F:
                for a in range(len(w.f)):
                    y=w.forward(x,a);ops+=1
                    if y in sf:continue
                    sf.add(y)
                    if anti:
                        if any(z&~y==0 for z in af):continue
                        af.append(y)
                    N.append((y,p+(a,)))
                    for b,q in B:
                        if y&~b==0:return p+(a,)+q,ops
            F=N
        else:
            N=[]
            for x,p in B:
                for a in range(len(w.f)):
                    y=w.backward(x,a);ops+=1
                    if not y or y in sb:continue
                    sb.add(y)
                    if anti:
                        if any(y&~z==0 for z in ab):continue
                        ab.append(y)
                    N.append((y,(a,)+p))
                    for f,q in F:
                        if f&~y==0:return q+(a,)+p,ops
            B=N
    raise ValueError
R={'bfs_generar':lambda w,s,g:fwd_gen(w,s,g,False),'antichain_adelante':lambda w,s,g:fwd_gen(w,s,g,True),'bidireccional':lambda w,s,g:bidi(w,s,g,False),'bidi_antichain':lambda w,s,g:bidi(w,s,g,True)}
def one(w,m):
    t=time.perf_counter_ns();ops=0;L=[]
    if m not in R:
        r=I.execute(w,m);return r['total'],r['ops'],r['length']
    for s,g in w.tasks:
        p,o=R[m](w,s,g);ops+=o;x=s
        for a in p:x=w.forward(x,a)
        assert x&~g==0;L.append(len(p))
    return (time.perf_counter_ns()-t)/1e6,ops,sum(L)
if __name__=='__main__':
    s0,n,out,fam=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5].split(',');rows=[]
    for kind in fam:
        for i in range(n):
            w=Big(49,kind,s0+i) if kind=='grid49' else I.World({'random':24,'reset':14,'grid':25}[kind],kind,s0+i)
            # longitud tarea a tarea contra la BFS original
            for s,g in w.tasks:
                ref=len(I.solve_forward(w,s,g)[0]);assert all(len(f(w,s,g)[0])==ref for f in R.values()),(kind,i)
                for pr in (0,1):assert len(I.Reverse(w,g,pr).query(s))==ref
            ms=['forward','fcache','reverse','dominance',*R];res=collections.defaultdict(list)
            for rep in range(4):
                random.Random(s0+i+rep).shuffle(ms)
                for m in ms:
                    v=one(w,m)
                    if rep:res[m].append(v)
            assert len({v[0][2] for v in res.values()})==1
            rows.append(dict(kind=kind,seed=s0+i,m={m:[statistics.median(x[0] for x in v),v[0][1],v[0][2]] for m,v in res.items()}))
    json.dump(rows,open(out,'w'))
