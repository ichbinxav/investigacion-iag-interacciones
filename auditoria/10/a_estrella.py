"""H70: A* con cota por estados sueltos frente a la bidireccional. Uso: CARPETA_H74 CARPETA_cz_h74 semilla n familias"""
import sys;sys.path[:0]=sys.argv[1:3]
import heapq,time,statistics as st,random,collections,numpy as np
import irreversible as I
from rival_irreversible import Big,bidi
def astar(w,s,g):
    # niveles[k] = estados sueltos que llegan a g en <=k pasos. h(S)=menor k con S dentro de niveles[k]: nunca exagera.
    if s&~g==0:return (),0,0
    F=len(w.f);niv=[g];c=0
    while s&~niv[-1]:
        x=niv[-1];y=x;nuevo=x&~niv[-2] if len(niv)>1 else x
        for a in range(F):y|=w.backward(nuevo,a);c+=1
        if y==x:raise ValueError
        niv.append(y)
    cerrado=[False]
    def h(z):
        for k,l in enumerate(niv):
            if z&~l==0:return k
        while not cerrado[0]:                      # ampliar niveles solo si hace falta
            x=niv[-1];y=x;nuevo=x&~niv[-2] if len(niv)>1 else x
            for a in range(F):y|=w.backward(nuevo,a);cc[0]+=1
            if y==x:cerrado[0]=True;break
            niv.append(y)
            if z&~y==0:return len(niv)-1
        return None                                # algun estado no llega nunca a la meta: poda segura
    cc=[c];ops=0;n=0;q=[(h(s),0,0,s,())];best={s:0}
    while q:
        f,mg,_,x,p=heapq.heappop(q)
        if best[x]<len(p):continue
        if x&~g==0:return p,ops,cc[0]
        for a in range(F):
            y=w.forward(x,a);ops+=1;d=len(p)+1
            if best.get(y,1<<30)<=d:continue
            hy=h(y)
            if hy is None:continue
            best[y]=d;n+=1
            if y&~g==0 and d<=f:return p+(a,),ops,cc[0]
            heapq.heappush(q,(d+hy,-d,n,y,p+(a,)))
    raise ValueError
def bi(w,s,g):p,o=bidi(w,s,g,False);return p,o,0
def corre(w,f):
    t=time.perf_counter_ns();o=c=0;L=[]
    for s,g in w.tasks:
        p,a,b=f(w,s,g);o+=a;c+=b;x=s
        for m in p:x=w.forward(x,m)
        assert x&~g==0;L.append(len(p))
    return (time.perf_counter_ns()-t)/1e6,o,c,L
R=np.random.default_rng(1)
s0,n=int(sys.argv[3]),int(sys.argv[4])
for kind in sys.argv[5].split(','):
    v=[];rep=[]
    for i in range(n):
        w=Big(49,kind,s0+i) if kind=='grid49' else I.World({'random':24,'reset':14,'grid':25}[kind],kind,s0+i)
        rep.append((50-len({g for _,g in w.tasks}),50-len({s for s,_ in w.tasks})))
        T=collections.defaultdict(list)
        for r in range(4):
            for m in random.Random(i+r).sample(['bi','as'],2):
                z=corre(w,dict(bi=bi,**{'as':astar})[m])
                if r:T[m].append(z)
        assert T['bi'][0][3]==T['as'][0][3],(kind,i)
        v.append([st.median(z[0] for z in T['bi']),st.median(z[0] for z in T['as']),T['bi'][0][1],T['as'][0][1],T['as'][0][2]])
    a=np.array(v,float);i=R.integers(0,n,(4000,n))
    ci=lambda x,y:'%.1f %% [%.1f, %.1f]'%(100*(1-x.sum()/y.sum()),*np.percentile(100*(1-x[i].sum(1)/y[i].sum(1)),[2.5,97.5]))
    m=a.mean(0)
    print(kind,n,'| bidireccional ms %.2f exp %.0f | A* ms %.2f exp %.0f cota %.0f'%(m[0],m[2],m[1],m[3],m[4]),'| ahorro tiempo de A*',ci(a[:,1],a[:,0]),'| ahorro exp+cota',ci(a[:,3]+a[:,4],a[:,2]),'| repetidas de 50: metas %.1f salidas %.1f'%tuple(np.mean(rep,0)),flush=True)
