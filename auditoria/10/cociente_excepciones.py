"""H71 con dano: cociente exacto frente a cociente aproximado comprobado al ejecutar. Uso: CARPETA_H74 semilla n
El aproximado agrupa por lo observado hasta profundidad d, toma por clase la transicion mayoritaria (de una muestra de m
estados por clase) y nunca da por buena una respuesta sin ejecutarla. Si falla, o si el modelo dice "no hay camino", BFS real."""
import sys;sys.path.insert(0,sys.argv[1])
import random,time,collections,numpy as np
from quotient import partition,plan,world
def rejilla225(seed):
    from transfer import build
    r=random.Random(seed);w=15;k=225;base=[[max(0,min(w-1,j%w+dx))+w*max(0,min(w-1,j//w+dy)) for j in range(k)] for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]]
    col=[2]*k;p,q=r.sample(range(k),2);col[p]=0;col[q]=1;f,o=build(k,16,base,col,r);return f,o,[(r.randrange(len(o)),r.randrange(2)) for _ in range(50)]
def cod(xs):
    l={};return [l.setdefault(x,len(l)) for x in xs]
def aprox(f,o,d):
    c=cod(o)
    for _ in range(d):c=cod([(c[i],*(c[t[i]] for t in f)) for i in range(len(o))])
    k=max(c)+1;n=collections.Counter(c)
    vot=[[collections.Counter() for _ in range(k)] for _ in f]
    for a,t in enumerate(f):
        for i,y in enumerate(t):vot[a][c[i]][c[y]]+=1
    ff=[[v.most_common(1)[0][0] for v in V] for V in vot];oo=[0]*k
    for i,z in enumerate(c):oo[z]=o[i]
    return c,ff,oo
def politica(ff,oo):
    inc=[[] for _ in oo]
    for a,t in enumerate(ff):
        for i,y in enumerate(t):inc[y].append((i,a))
    R={}
    for g in range(3):
        act={i:-1 for i,v in enumerate(oo) if v==g};q=collections.deque(act)
        while q:
            x=q.popleft()
            for y,a in inc[x]:
                if y not in act:act[y]=a;q.append(y)
        R[g]=act
    return R
def prueba(f,o,tareas,d):
    t0=time.perf_counter_ns();c,ff,oo=aprox(f,o,d);P=politica(ff,oo);t1=time.perf_counter_ns();L=[];dir_=0
    for s,g in tareas:
        x=s;n=0;ok=o[x]==g;vis={x}
        while not ok:                      # politica en lazo cerrado: mira en que clase esta tras cada paso
            a=P[g].get(c[x])
            if a is None or a<0:break
            x=f[a][x];n+=1;ok=o[x]==g
            if x in vis and not ok:break
            vis.add(x)
        if ok:L.append(n);dir_+=1
        else:p=plan(f,o,s,g)[0];L.append(None if p is None else len(p))
    return len(oo),L,dir_,(t1-t0)/1e6,(time.perf_counter_ns()-t1)/1e6
s0,n=int(sys.argv[2]),int(sys.argv[3])
print('mundo | dano %de transiciones | clases exacto | d: clases, % resueltas por el modelo sin BFS, % optimas, ms preparar, ms 50 tareas | BFS directa ms 50')
for nom,mk,ds in [('mapa16x64',lambda s:world(s,'random',16,64),(1,2,3)),('rejilla25x64',lambda s:world(s,'grid',25,64),(2,3,4)),('rejilla225x16',rejilla225,(8,28))]:
    for dano in (0,'1',.01,.05,.10,.30):
        E=[];B=[];A=collections.defaultdict(list)
        for i in range(n if nom!='rejilla225x16' else max(3,n//3)):
            f,o,ta=mk(s0+i);r=random.Random(s0+7*i);N=4*len(o);m=1 if dano=='1' else int(dano*N)
            for z in r.sample(range(N),m):f[z%4][z//4]=r.randrange(len(o))
            if dano in(0,'1',.05):E.append(max(partition(o,f)[0])+1)
            t=time.perf_counter_ns();ref=[plan(f,o,x,g)[0] for x,g in ta];B.append((time.perf_counter_ns()-t)/1e6);ref=[None if p is None else len(p) for p in ref]
            for d in ds:
                k,L,q,pr,ej=prueba(f,o,ta,d);assert [x is None for x in L]==[x is None for x in ref]
                sol=sum(x is not None for x in ref);A[d].append((k,100*q/sol,100*sum(x==y for x,y in zip(L,ref) if y is not None)/sol,pr,ej,sum(x or 0 for x in L)/max(1,sum(x or 0 for x in ref))))
        print(nom,dano,'| exacto',np.median(E) if E else '-','|',' ; '.join('d%d: %.0f cl, %.1f %%, %.1f %%, %.1f ms, %.2f ms, largo x%.2f'%(d,np.median([v[0] for v in A[d]]),*np.mean([v[1:] for v in A[d]],0)) for d in ds),'| BFS %.2f'%np.mean(B),flush=True)
