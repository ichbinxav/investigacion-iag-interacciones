"""H71 con dano: cociente exacto (autor) frente a cociente tolerante. Uso: CARPETA_H74 semilla n mundo m"""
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
    s0,n,nom,m=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5])
    mk={'mapa16x64':lambda s:world(s,'random',16,64),'rejilla25x64':lambda s:world(s,'grid',25,64),'rejilla225x16':rejilla225}[nom]
    for dano in (0,'1',.01,.05,.10,.30):
        Z=[]
        for i in range(n):
            f,o,ta=mk(s0+i);r=random.Random(s0+7*i);N=4*len(o)
            for z in r.sample(range(N),1 if dano=='1' else int(dano*N)):f[z%4][z//4]=r.randrange(len(o))
            t=time.perf_counter_ns();ref=[plan(f,o,x,g)[0] for x,g in ta];bfs=(time.perf_counter_ns()-t)/1e6
            t=time.perf_counter_ns();ex=max(partition(o,f)[0])+1;te=(time.perf_counter_ns()-t)/1e6
            t=time.perf_counter_ns();c,ff,oo,malas=tolerante(f,o,m);P=politica(ff,oo);pr=(time.perf_counter_ns()-t)/1e6
            t=time.perf_counter_ns();L,solo=ejecuta(f,o,ta,c,P);ej=(time.perf_counter_ns()-t)/1e6
            sol=[(a,len(b)) for a,b in zip(L,ref) if b is not None]
            Z.append((ex,len(oo),malas/N*100,100*sum(a is not None for a,_ in sol)/len(sol),100*solo/len(sol),100*sum(a==b for a,b in sol)/len(sol),sum(a or 0 for a,_ in sol)/max(1,sum(b for a,b in sol if a is not None)),pr,ej,bfs,te))
        z=np.array(Z,float);u=z.mean(0)
        print(nom,'dano',dano,'mundos',n,'| clases exacto %.0f, tolerante %.0f (min %d max %d)'%(np.median(z[:,0]),np.median(z[:,1]),z[:,1].min(),z[:,1].max()),'| transiciones no explicadas %.1f %%'%u[2],'| resueltas %.1f %%, sin BFS %.1f %%, optimas %.1f %%, largo x%.2f'%tuple(u[3:7]),'| ms preparar %.1f, 50 tareas %.2f, BFS directa %.2f, exacto preparar %.1f'%tuple(u[7:]),flush=True)
