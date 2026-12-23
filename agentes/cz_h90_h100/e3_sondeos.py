"""E3: dos palabras de calibracion (H100) y verdad fuera de hipotesis."""
import numpy as np,random
from itertools import combinations
N=1<<20;P=[828960,64348];X=np.arange(N,dtype=np.uint32)
rules=[sum(1<<x for x in range(32) if sum(x>>i&1 for i in c)>=k) for c in combinations(range(5),3) for k in (1,2,3)]
def resp(t,x,w=5):
    t=np.array([t>>j&1 for j in range(1<<w)],dtype=np.uint32);y=np.zeros(len(x),dtype=np.uint32)
    for i in range(16):y|=t[(x>>i)&((1<<w)-1)]<<np.uint32(i)
    return y
Y=np.stack([resp(t,X) for t in rules]);n=np.zeros(N,int);s=np.sort(Y,axis=0);n=1+(s[1:]!=s[:-1]).sum(0)
best=int(n.max());print('(a) maximo de respuestas distintas con UNA palabra:',best,'de 30; palabras que separan las 30:',int((n==30).sum()),'ejemplo',int(np.argmax(n)))
one=int(np.argmax(n));code={int(Y[i,one]):i for i in range(30)}
rng=random.Random(7500000)
def r1(t,x):return sum((t>>(x>>i&31)&1)<<i for i in range(16))
def recover(f):
    t=seen=0
    for p in P:
        y=f(p)
        for i in range(16):
            a=p>>i&31;t|=(y>>i&1)<<a
    return t
def make(kind):
    a=rng.choice(rules);b=rng.choice([r for r in rules if r!=a])
    if kind=='regla 6 bits (dos reglas segun bit 6)':  # ventana de 6, lectura circular del bit 20 a 0
        return lambda x:sum(((b if (x>>(i+5)&1) else a)>>(x>>i&31)&1)<<i for i in range(16))
    if kind=='una posicion con otra regla':
        q=rng.randrange(16);return lambda x:(r1(a,x)&~(1<<q))|(r1(b,x)&(1<<q))
    if kind=='cambia con paridad global':return lambda x:r1(b if bin(x).count('1')&1 else a,x)
    if kind=='tabla local al azar (dentro de la hipotesis general)':
        t=rng.getrandbits(32);return lambda x:r1(t,x)
kinds=['regla 6 bits (dos reglas segun bit 6)','una posicion con otra regla','cambia con paridad global','tabla local al azar (dentro de la hipotesis general)']
for k in kinds:
    for modo in ('dos palabras','una palabra+familia'):
        fail={e:0 for e in (0,1,2,4,8)};M=2000;rej=0;err=[]
        for _ in range(M):
            f=make(k)
            if modo=='dos palabras':t=recover(f)
            else:
                i=code.get(f(one));t=None if i is None else rules[i]
            if t is None:rej+=1;continue
            used={one,*P};first=99
            for j in range(1,9):
                x=rng.randrange(N)
                if f(x)!=r1(t,x):first=j;break
            # falso solo si de verdad difiere: muestra de 200
            d=sum(f(x)!=r1(t,x) for x in (rng.randrange(N) for _ in range(200)))/200
            if d==0 and first==99:continue
            err.append(d)
            for e in fail:fail[e]+=first>e
        print('(b)',k,'|',modo,'| rechazos de entrada %.1f %%'%(100*rej/M),'| falsos % segun palabras extra',{e:round(100*v/M,2) for e,v in fail.items()},'| palabras mal contestadas, media %.1f %%'%(100*sum(err)/max(1,len(err))))
# leyes H98: a*x+b*v+c, coeficientes -3..3, una intervencion (-3,-2)
L={'gravity':(0,0,-1),'spring':(-1,0,0),'drag':(0,-1,0),'damped':(-1,-1,0),'free':(0,0,0)}
pred={a*-3+b*-2+c:v for v in L.values() for a,b,c in [v]};al=[(a,b,c) for a in range(-3,4) for b in range(-3,4) for c in range(-3,4)]
acc=[l for l in al if l not in L.values() and l[0]*-3+l[1]*-2+l[2] in pred]
print('H98: leyes lineales enteras fuera de las 5:',len(al)-5,'aceptadas en falso con una intervencion:',len(acc),'%.1f %%'%(100*len(acc)/(len(al)-5)))
for extra in ([(0,0)],[(0,0),(1,0)],):
    z=[l for l in acc if all(l[0]*x+l[1]*v+l[2]==pred[l[0]*-3+l[1]*-2+l[2]][0]*x+pred[l[0]*-3+l[1]*-2+l[2]][1]*v+pred[l[0]*-3+l[1]*-2+l[2]][2] for x,v in extra)];print('   con puntos extra',extra,'quedan',len(z))
