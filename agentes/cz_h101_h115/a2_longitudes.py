"""A2 (exploratorio, anadido despues de ver A): longitud corta al azar, contando bits."""
import sys,os,json,random
os.chdir(sys.argv[1]);sys.path.insert(0,'.')
from reuse import *
ops=atomic();lib=[v['model'] for v in json.load(open('library.json')).values()];T=[]
for idx,m in enumerate(lib):
    r=random.Random(910010000+idx);pool=[pipe(pipe(p,m),q) for p,q in product(ops,repeat=2)]
    i,j=r.randrange(6),r.randrange(6);T.append((pool,pipe(pipe(ops[i],m),ops[j])))
out={}
for n in ('activo',4,6,8,10,12,16,20):
    q=b=0;r=random.Random(9)
    for pool,t in T:
        ask=lambda x:run(t,x)
        if n=='activo':a,u=select(pool,ask,True)
        else:
            P=pool;u=[]
            while any(proof(P[0],z)[0] is not None for z in P[1:]):
                x=''.join(r.choices('01',k=n));u.append(x);y=ask(x);P=[z for z in P if run(z,x)==y]
                if len(u)>200:break
        q+=len(u);b+=sum(map(len,u))
    out[n]=(round(q/len(T),3),round(b/len(T),2))
print(out);json.dump(out,open(sys.argv[2],'w'))
