"""E: transferencia con plan comprobado por ejecucion. G: aprendizaje activo tipo L* contando transiciones leidas."""
import sys;sys.path.insert(0,sys.argv[1])
import random,time,statistics as st,collections,numpy as np
from quotient import plan,world
from transfer import build,qmodel,trial
from quotient import partition
def firma(t,o,x):
    r=[o[x]]
    for a in t:
        y=a[x];r.append(o[y]);r.extend(o[b[y]] for b in t)
    return tuple(r)
def E(seed,changed):
    r=random.Random(seed);k=16;base=[[r.randrange(k) for _ in range(k)] for _ in range(4)];colors=[r.randrange(3) for _ in range(k)]
    t,o=build(k,4,base,colors,r);c,f,out=qmodel(t,o);lib={(s,g):plan(f,out,s,g)[0] for s in range(len(out)) for g in range(3)}
    if changed:
        base=[x.copy() for x in base];a,j=r.randrange(4),r.randrange(k);base[a][j]=(base[a][j]+1)%k
    tt,oo=build(k,64,base,colors,r);tasks=[(r.randrange(len(oo)),r.randrange(3)) for _ in range(50)]
    ref=[plan(tt,oo,x,g)[0] for x,g in tasks]
    t0=time.perf_counter_ns();d=[plan(tt,oo,x,g)[0] for x,g in tasks];bfs=(time.perf_counter_ns()-t0)/1e6
    t0=time.perf_counter_ns();src={}
    for s in range(len(out)):src[firma(f,out,s)]=s
    reuse=opt=fail=0
    for (x,g),q in zip(tasks,ref):
        s=src.get(firma(tt,oo,x));p=lib[s,g] if s is not None else None
        ok=False
        if p is not None:
            z=x
            for a in p:z=tt[a][z]
            ok=oo[z]==g
        if ok:reuse+=1;opt+=len(p)==len(q)
        else:fail+=1;plan(tt,oo,x,g)
    fir=(time.perf_counter_ns()-t0)/1e6
    j=trial(seed,changed);return bfs,fir,j['transfer_ms'],j['fresh_ms'],reuse,opt,sum(q is not None for q in ref),j['accepted']
print('E TRANSFERENCIA 100 pares nuevos por caso, 50 tareas; ms medios')
for ch in (False,True):
    v=[E(7430000+i,ch) for i in range(100)];m=np.array(v,float);sol=m[:,6].sum()
    R=np.random.default_rng(3);i=R.integers(0,100,(3000,100));pc=lambda c:'%.1f [%.1f, %.1f]'%(100*m[:,c].sum()/sol,*np.percentile(100*m[i,c].sum(1)/m[i,6].sum(1),[2.5,97.5]))
    print('alterado' if ch else 'equivalente','BFS directa %.3f | firma+comprobar %.3f | refinamiento conjunto (autor) %.2f | desde cero (autor) %.2f'%tuple(m[:,:4].mean(0)),'| resolubles',int(sol),'reutilizados %',pc(4),'optimos %',pc(5),'| aceptadas por el autor',int(m[:,7].sum()),'de 5000')
def grid225(seed):
    r=random.Random(seed);w=15;k=225;base=[[max(0,min(w-1,j%w+dx))+w*max(0,min(w-1,j//w+dy)) for j in range(k)] for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]]
    col=[2]*k;p,q=r.sample(range(k),2);col[p]=0;col[q]=1;f,o=build(k,16,base,col,r);return f,o,[(r.randrange(len(o)),r.randrange(2)) for _ in range(50)]
def G(f,o,tasks):
    n=len(o);read=set()
    def step(x,a):read.add((x,a));return f[a][x]
    W=[()]+[(a,) for a in range(4)];memo={}
    def sig(x):
        r=[]
        for w in W:
            y=x
            for a in w:y=step(y,a)
            r.append(o[y])
        return tuple(r)
    ok=opt=sol=0;ce=0;rep={};edge={}
    for s,g in tasks:
        ref=plan(f,o,s,g)[0];done=False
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
            ce+=1;W+= [p[i:] for i in range(len(p)) if p[i:] not in W];rep={};edge={}
        if ref is not None:sol+=1;ok+=done;opt+=done and len(p)==len(ref)
    L=len(read);read2=set()
    for s,g in tasks:   # BFS directa contando lecturas distintas
        q=collections.deque([s]);seen={s};fin=o[s]==g
        while q and not fin:
            x=q.popleft()
            for a in range(4):
                y=f[a][x];read2.add((x,a))
                if o[y]==g:fin=True;break
                if y not in seen:seen.add(y);q.append(y)
    return 4*n,L,len(read2),sol,ok,opt,len(rep),ce
print('G ACTIVO tipo L*: medias de transiciones distintas leidas en 50 tareas, 30 mundos')
for name,mk in [('mapa16 x256',lambda s:world(s,'random',16,256)),('rejilla25 x256',lambda s:world(s,'grid',25,256)),('rejilla225 x16',grid225)]:
    m=np.array([G(*mk(7440000+i)) for i in range(30)],float);a=m.mean(0)
    print(name,'cociente completo lee %d | activo %.0f | BFS directa %.0f | resolubles %d, planes correctos %.1f %%, optimos %.1f %% | clases halladas %.1f, contraejemplos %.1f'%(a[0],a[1],a[2],m[:,3].sum(),100*m[:,4].sum()/m[:,3].sum(),100*m[:,5].sum()/m[:,3].sum(),a[6],a[7]))
