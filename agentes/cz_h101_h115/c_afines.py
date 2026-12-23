"""C. Decision exacta de afinidad en toda longitud con cuatro copias + fuerza bruta de las 13 operaciones."""
import sys,os,json
from collections import deque,Counter
os.chdir(sys.argv[1]);sys.path.insert(0,'.')
from h91_domain import Domain
from learner import run
def decide(m):
    # estados de x, y, x^y, 0 leidos a la vez; el defecto es el XOR de los cuatro 'complementar'
    f=[int(r['0'][1]) for r in m];nx=[(r['0'][0],r['1'][0]) for r in m]
    s=(0,0,0,0);seen={s:None};q=deque([s])
    while q:
        s=q.popleft()
        if f[s[0]]^f[s[1]]^f[s[2]]^f[s[3]]:
            x=y='';u=s
            while seen[u] is not None:
                u,a,b=seen[u];x=str(a)+x;y=str(b)+y
            return len(x)+1,x+'0',y+'0',len(seen)
        for a in (0,1):
            for b in (0,1):
                t=(nx[s[0]][a],nx[s[1]][b],nx[s[2]][a^b],nx[s[3]][0])
                if t not in seen:seen[t]=(s,a,b);q.append(t)
    return None,None,None,len(seen)
rows=json.load(open('bijective.json'))['rows'];c=Counter();old=Counter();chk=0
for r in rows:
    m=r['model'];n,x,y,_=decide(m);c[n]+=1
    if n:
        F=lambda w:int(run(m,w),2);z=format(int(x,2)^int(y,2),'0%db'%n)
        assert F(x)^F(y)^F(z)^F('0'*n);chk+=1
print('longitud minima del testigo:',dict(sorted(c.items(),key=lambda t:(t[0] is None,t[0] or 0))),'verificados',chk)
res={}
for n in range(3,10):
    d=Domain(2,3,'bits');k=[]
    ins=[tuple(map(int,format(i,'0%db'%n))) for i in range(1<<n)]
    for name,fn in zip(d.names,d.fs):
        o=[fn(x) for x in ins]
        if any(len(v)>n for v in o):s='ALARGA'
        elif any(len(v)<n for v in o):s='acorta'
        elif len(set(o))<1<<n:s='choca'
        else:
            T=[int(''.join(map(str,v)),2) for v in o]
            s='afin' if all(T[x]^T[1<<j]^T[x^(1<<j)]^T[0]==0 for x in range(1<<n) for j in range(n)) else 'NO AFIN'
        k.append((name,s))
    res[n]=dict(k)
assert all(res[n]==res[3] for n in res);print(res[3])
json.dump(dict(minima={str(k):v for k,v in c.items()},ops=res[3]),open(sys.argv[2],'w'),indent=1)
