"""H72, aprendizaje activo: original frente a corregido. Uso: CARPETA_H74 semilla n mundos(mapa,rej25,rej225)
Fallo original: si el modelo dice 'no hay camino', se acepta sin comprobar (break) y la tarea queda sin resolver.
Corregido: se comprueba con BFS real (leyendo transiciones) y el camino real aporta sus sufijos como palabras que distinguen.
Tercer rival, 'bfs_memoria': BFS directa que ademas para al topar con un estado de un camino ya resuelto para esa meta (pierde optimalidad, no correccion)."""
import sys;sys.path.insert(0,sys.argv[1])
import random,collections,numpy as np
from quotient import plan,world
from transfer import build
def rej225(seed):
    r=random.Random(seed);w=15;k=225;base=[[max(0,min(w-1,j%w+dx))+w*max(0,min(w-1,j//w+dy)) for j in range(k)] for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]]
    col=[2]*k;p,q=r.sample(range(k),2);col[p]=0;col[q]=1;f,o=build(k,16,base,col,r);return f,o,[(r.randrange(len(o)),r.randrange(2)) for _ in range(50)]
def activo(f,o,tasks,refs,arreglo,tope=400):
    read=set()
    def step(x,a):read.add((x,a));return f[a][x]
    W=[()]+[(a,) for a in range(4)];rep={};edge={};cs={};ok=opt=resc=0;V=set(W)
    def sig(x):
        r=cs.get(x)
        if r is None or len(r)<len(W):
            r=list(r or ())
            for w in W[len(r):]:
                y=x
                for a in w:y=step(y,a)
                r.append(o[y])
            cs[x]=r=tuple(r)
        return r
    for (s,g),ref in zip(tasks,refs):
        p=None;done=False
        for _ in range(60):
            c0=sig(s);rep.setdefault(c0,s);q=collections.deque([(c0,())]);seen={c0};p=None
            while q:
                c,w=q.popleft()
                if o[rep[c]]==g:p=w;break
                for a in range(4):
                    d=edge.get((c,a))
                    if d is None:
                        y=step(rep[c],a);d=sig(y);rep.setdefault(d,y);edge[c,a]=d
                    if d not in seen:seen.add(d);q.append((d,w+(a,)))
            if p is None:break
            y=s
            for a in p:y=step(y,a)
            if o[y]==g:done=True;break
            nu=[p[i:] for i in range(len(p)) if p[i:] not in V];W+=nu;V.update(nu);rep={};edge={}
            if not nu:break
        if not done and arreglo:
            resc+=1;q=collections.deque([(s,())]);seen={s};p=None      # BFS real, contando lecturas
            while q and p is None:
                x,w=q.popleft()
                if o[x]==g:p=w;break
                for a in range(4):
                    y=step(x,a)
                    if y not in seen:
                        seen.add(y)
                        if o[y]==g:p=w+(a,);break
                        q.append((y,w+(a,)))
            done=p is not None
            if done and len(W)<tope:
                nu=[p[i:] for i in range(len(p)) if p[i:] not in V];W+=nu;V.update(nu)
                if nu:rep={};edge={}
        if ref is not None:ok+=done;opt+=done and len(p)==len(ref)
    return len(read),ok,opt,resc
def bfsm(f,o,tasks,mem):
    read=set();M={}
    for s,g in tasks:
        q=collections.deque([s]);par={s:None};fin=s if o[s]==g or(mem and (s,g) in M) else None
        while q and fin is None:
            x=q.popleft()
            for a in range(4):
                y=f[a][x];read.add((x,a))
                if y not in par:
                    par[y]=x;q.append(y)
                    if o[y]==g or(mem and (y,g) in M):fin=y;break
        if fin is not None:
            while fin is not None:M[fin,g]=1;fin=par[fin]
    return len(read)
R=np.random.default_rng(2);s0,n=int(sys.argv[2]),int(sys.argv[3])
for nom in sys.argv[4].split(','):
    mk={'mapa':lambda s:world(s,'random',16,256),'rej25':lambda s:world(s,'grid',25,256),'rej225':rej225}[nom];Z=[]
    for i in range(n):
        f,o,t=mk(s0+i);refs=[plan(f,o,*x)[0] for x in t];sol=sum(x is not None for x in refs)
        a=activo(f,o,t,refs,False);b=activo(f,o,t,refs,True);Z.append([sol,*a[:3],*b,bfsm(f,o,t,0),bfsm(f,o,t,1),4*len(o)])
    z=np.array(Z,float);i=R.integers(0,n,(4000,n));T=z[:,0].sum()
    ah=100*(1-z[i,4].sum(1)/z[i,8].sum(1))
    print(nom,n,'mundos | original: lee %.0f, correctas %.1f %%, optimas %.1f %%'%(z[:,1].mean(),100*z[:,2].sum()/T,100*z[:,3].sum()/T),
     '| corregido: lee %.0f, correctas %.1f %%, optimas %.1f %%, rescates %.1f'%(z[:,4].mean(),100*z[:,5].sum()/T,100*z[:,6].sum()/T,z[:,7].mean()),
     '| BFS directa lee %.0f, con memoria de caminos %.0f, cociente %.0f'%tuple(z[:,8:].mean(0)),'| ahorro de lecturas del corregido frente a BFS %.1f %% [%.1f, %.1f]'%(100*(1-z[:,4].sum()/z[:,8].sum()),*np.percentile(ah,[2.5,97.5])),flush=True)
