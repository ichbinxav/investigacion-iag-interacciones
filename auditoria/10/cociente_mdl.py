"""H71 con dano: m fijo 4 frente a m elegido por longitud de descripcion. Uso: CARPETA_H74 semilla n mundo"""
import math
import sys;sys.path.insert(0,sys.argv[1])
import random,time,collections,numpy as np
from quotient import partition,plan,world
from transfer import build
def cod(xs):
    l={};return [l.setdefault(x,len(l)) for x in xs]
def tolerante(f,o,m,tope=100):
    n=len(o);c=cod(o);k=max(c)+1
    for _ in range(tope):
        g=collections.defaultdict(lambda:collections.defaultdict(list))
        for i in range(n):g[c[i]][tuple(c[t[i]] for t in f)].append(i)
        d=[0]*n;z=0
        for cl,partes in g.items():
            gr=[(s,v) for s,v in partes.items() if len(v)>=m] or [max(partes.items(),key=lambda x:len(x[1]))]
            gr.sort(key=lambda x:-len(x[1]));num={s:z+j for j,(s,_) in enumerate(gr)};z+=len(gr)
            for s,v in partes.items():
                q=num.get(s)
                if q is None:q=num[max(gr,key=lambda x:sum(a==b for a,b in zip(x[0],s)))[0]]
                for i in v:d[i]=q
        c=d
        if z==k:break
        k=z
    vot=[[collections.Counter() for _ in range(k)] for _ in f];oo=[None]*k;malas=0
    for i,x in enumerate(c):
        oo[x]=o[i]
        for a,t in enumerate(f):vot[a][x][c[t[i]]]+=1
    ff=[[v.most_common(1)[0][0] for v in V] for V in vot]
    malas=sum(sum(v.values())-v.most_common(1)[0][1] for V in vot for v in V)
    return c,ff,oo,malas
def bits(c,ff,oo,malas,n):
    k=len(oo);h=collections.Counter(c);lk=math.log2(max(2,k))
    return 4*k*lk+k*math.log2(3)+sum(-v*math.log2(v/n) for v in h.values())+malas*(math.log2(4*n)+lk)
def elige(f,o):
    M=[]
    for m in (2,4,8,16,32):
        c,ff,oo,malas=tolerante(f,o,m);M.append((bits(c,ff,oo,malas,len(o)),m,(c,ff,oo,malas)))
    return min(M,key=lambda x:x[0])[1:]
def politica(ff,oo):
    inc=[[] for _ in oo];R={}
    for a,t in enumerate(ff):
        for i,y in enumerate(t):inc[y].append((i,a))
    for g in range(3):
        act={i:-1 for i,v in enumerate(oo) if v==g};q=collections.deque(act)
        while q:
            for y,a in inc[q.popleft()]:
                if y not in act:act[y]=a;q.append(y)
        R[g]=act
    return R
def rejilla225(seed):
    r=random.Random(seed);w=15;k=225;base=[[max(0,min(w-1,j%w+dx))+w*max(0,min(w-1,j//w+dy)) for j in range(k)] for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]]
    col=[2]*k;p,q=r.sample(range(k),2);col[p]=0;col[q]=1;f,o=build(k,16,base,col,r);return f,o,[(r.randrange(len(o)),r.randrange(2)) for _ in range(50)]
def ejecuta(f,o,tareas,c,P):
    L=[];solo=0
    for s,g in tareas:
        x=s;n=0;vis={x}
        while o[x]!=g:
            a=P[g].get(c[x])
            if a is None or a<0:break
            x=f[a][x];n+=1
            if x in vis:break
            vis.add(x)
        if o[x]==g:solo+=1;L.append(n)
        else:p=plan(f,o,x,g)[0];L.append(None if p is None else n+len(p))
    return L,solo
if __name__=='__main__':
    s0,n,nom=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    mk={'mapa16x64':lambda s:world(s,'random',16,64),'rejilla25x64':lambda s:world(s,'grid',25,64),'rejilla225x16':rejilla225}[nom]
    danos=[x if x=='1' else float(x) for x in sys.argv[5].split(',')];R=np.random.default_rng(3)
    for dano in danos:
        Z={'m4':[],'mdl':[]};ms=[];T=[]
        for i in range(n):
            f,o,ta=mk(s0+i);r=random.Random(s0+7*i);N=4*len(o)
            for z in r.sample(range(N),1 if dano=='1' else int(dano*N)):f[z%4][z//4]=r.randrange(len(o))
            t=time.perf_counter_ns();ref=[plan(f,o,x,g)[0] for x,g in ta];bfs=(time.perf_counter_ns()-t)/1e6
            for que in Z:
                t=time.perf_counter_ns()
                if que=='m4':mod=tolerante(f,o,4)
                else:m,mod=elige(f,o);ms.append(m)
                c,ff,oo,malas=mod;P=politica(ff,oo);pr=(time.perf_counter_ns()-t)/1e6
                L,solo=ejecuta(f,o,ta,c,P);sol=[(a,len(b)) for a,b in zip(L,ref) if b is not None]
                Z[que].append((len(oo),100*malas/N,100*sum(a is not None for a,_ in sol)/len(sol),100*solo/len(sol),100*sum(a==b for a,b in sol)/len(sol),sum(a or 0 for a,_ in sol)/max(1,sum(b for a,b in sol if a is not None)),pr))
            T.append(bfs)
        A={q:np.array(v,float) for q,v in Z.items()};ix=R.integers(0,n,(3000,n))
        dif=lambda j:'%+.1f [%.1f, %.1f]'%((A['mdl']-A['m4'])[:,j].mean(),*np.percentile((A['mdl']-A['m4'])[ix,j].mean(1),[2.5,97.5]))
        print(nom,'dano',dano,'n',n,*['| %s: clases %.0f, sin explicar %.1f %%, resueltas %.1f %%, sin BFS %.1f %%, optimas %.1f %%, largo x%.2f, preparar %.0f ms'%(q,np.median(v[:,0]),*v[:,1:].mean(0)) for q,v in A.items()],'| m elegidos',dict(collections.Counter(ms)),'| mdl-m4: sin BFS',dif(3),'optimas',dif(4),'sin explicar',dif(1),'| BFS 50 tareas %.1f ms'%np.mean(T),flush=True)
