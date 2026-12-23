"""10: H80 disperso. Politica con horizonte frente a identificar del todo.
D(b,s,t): coste esperado de atender la demanda en s y t demandas futuras uniformes, con conjunto b de reglas vivas.
Exacto para |b|<=K; por encima: elige entre las mejores preguntas por entropia y las que resuelven la demanda, con cota I(b).
Uso: t10.py RUTA mundos semilla K"""
import sys,random,functools,math
sys.path.insert(0,sys.argv[1]);sys.setrecursionlimit(100000)
from experiment import Domain,World,Agent
W,S0,K=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
def crea(d):
    bc=int.bit_count
    @functools.lru_cache(None)
    def partes(b):
        """particiones distintas: lista de (tupla de grupos, estado representante, lista de estados)"""
        z={}
        for x in range(d.S):
            g=tuple(sorted(v for _,v in d.parts(b,x)));z.setdefault(g,[]).append(x)
        return z
    @functools.lru_cache(None)
    def I(b):  # identificar del todo por entropia
        if bc(b)<2:return 0.
        x=ent(b);return 1+sum(bc(v)*I(v) for _,v in d.parts(b,x))/bc(b)
    @functools.lru_cache(None)
    def ent(b):return max((d.entropy(b,x),x) for x in range(d.S))[1]
    @functools.lru_cache(None)
    def F(b,t):  # coste futuro con t demandas pendientes, estado aun no conocido
        n=bc(b)
        if n<2 or t<=0:return 0.
        if n>K:
            # cota superior: seguir atendiendo solo lo pedido una vez y luego identificar
            z=partes(b);amb=sum(len(xs) for g,xs in z.items() if len(g)>1)/d.S
            return min(I(b)*(1-(1-amb)**t), 99.)
        return sum(len(xs)*(F(b,t-1) if len(g)==1 else D(b,g,t-1)[0]) for g,xs in partes(b).items())/d.S
    @functools.lru_cache(None)
    def D(b,g,t):  # hay que resolver a que grupo de g pertenece la regla
        n=bc(b);best=(1e9,None);z=partes(b)
        ops=[(h,xs) for h,xs in z.items() if len(h)>1]
        if n>K:
            e=sorted(ops,key=lambda o:-d.entropy(b,o[1][0]))[:4];r=[o for o in ops if all(any(u&w==u for w in g) for u in o[0])]
            r=sorted(r,key=lambda o:-d.entropy(b,o[1][0]))[:4];ops=e+[o for o in r if o not in e]
        for h,xs in ops:
            c=1.
            for v in h:
                k=[w&v for w in g if w&v]
                if len(k)==1:c+=bc(v)*F(v,t)/n
                else:c+=bc(v)*D(v,tuple(sorted(k)),t)[0]/n
                if c>=best[0]:break
            if c<best[0]:best=(c,xs[0])
        return best
    def pregunta(b,s,t):return D(b,tuple(sorted(v for _,v in d.parts(b,s))),t)[1]
    return pregunta
CU=[max(z for z in (0,1,2,3,4,6,8,12,16,24,32,48) if z<=t) for t in range(49)]
def corre(d,w,pre,modo,tareas):
    b=[d.all]*d.A;n=0;visto=[0]*d.A;tot=[0]*d.A
    for _,p in tareas:
        for a in p:tot[a]+=1
    hechas=0
    corte=None
    for i,(s,p) in enumerate(tareas):
        if i==40:corte=(n,b[:])
        for a in p:
            visto[a]+=1
            t=tot[a]-visto[a] if modo=='oraculo' else visto[a] if modo=='lindy' else modo
            while d.pred(b[a],s) is None:
                x=pre(b[a],s,CU[min(t,48)]);y=w.f[a][x];n+=1;b[a]&=d.mask(x,y)
            s=d.pred(b[a],s)
    if corte is None:corte=(n,b[:])
    return corte[0],n,corte[1]
if __name__=='__main__':
    import time;t0=time.time();F_={};C_={}
    for q,nn in ((2,5),(3,4)):
        d=Domain(q,nn,24);pre=crea(d)
        for i in range(W):
            w=World(d,S0+i);o=lambda a,x:w.f[a][x]
            for m in ('lazy_symbolic','refine_plus'):
                g=Agent(d,m,i)
                for s,p in w.train:g.task(o,s,p);g.explore(o)
                c=len(g.log);f=g.frozen(w.test);C_.setdefault(m,[]).append(sum(y is not None for y in f)/.6)
                for s,p in w.test:g.task(o,s,p)
                F_.setdefault(m,[]).append((c,len(g.log)))
            for m,ts in (('oraculo',w.train),('oraculo100',w.train+w.test),('lindy',w.train+w.test)):
                c,n,bb=corre(d,w,pre,'oraculo' if m.startswith('ora') else 'lindy',ts);F_.setdefault(m,[]).append((c,n))
                ok=0
                for s,p in w.test:
                    for a in p:
                        s=d.pred(bb[a],s)
                        if s is None:break
                    ok+=s is not None
                C_.setdefault(m,[]).append(ok/.6)
        print(q,round(time.time()-t0,1),'s',flush=True)
    import json;json.dump(F_,open('t10_%d.json'%S0,'w'));r=random.Random(8);N=2*W
    for m in F_:
        S=m.ljust(14)
        for k,et in ((0,'40 tareas'),(1,'40+60')):
            if m=='oraculo' and k:continue
            D_=[a[k]-b[k] for a,b in zip(F_[m],F_['lazy_symbolic'])];base=sum(x[k] for x in F_['lazy_symbolic'])/N
            v=sorted(sum(r.choices(D_,k=N))/N for _ in range(4000));S+=f" | {et}: {sum(x[k] for x in F_[m])/N:.2f} dif {sum(D_)/N:+.2f} [{v[99]:+.2f};{v[3899]:+.2f}] ({100*sum(D_)/N/base:+.1f} %)"
        print(S,'| cobertura tras 40: %.1f %%'%(sum(C_[m])/N))
