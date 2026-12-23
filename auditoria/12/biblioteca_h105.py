"""H105: cuantas de las 338 instrucciones siguen siendo distintas si se permite componer con H91 y entre ellas.
Uso: biblioteca_h105.py CARPETA_H101"""
import sys,json
from collections import Counter,deque
sys.setrecursionlimit(10000)
L=json.load(open(sys.argv[1]+"/library.json"));N=8;U=1<<N   # palabras de 8 bits; causal, incluye las cortas como prefijos
def run(m,x):
    s=0;o=''
    for a in x:s,y=m[s][a];o+=y
    return o
def igual(ms,x2):   # igualdad exacta en toda longitud de dos cadenas de maquinas letra a letra
    def paso(c,e,a):
        e=list(e)
        for i,m in enumerate(c):e[i],a=m[e[i]][a]
        return tuple(e),a
    q=deque([((0,)*len(ms),(0,)*len(x2))]);seen=set(q)
    while q:
        u,v=q.popleft()
        for a in '01':
            u2,y=paso(ms,u,a);v2,z=paso(x2,v,a)
            if y!=z:return False
            if (u2,v2) not in seen:seen.add((u2,v2));q.append((u2,v2))
    return True
I=[{a:[0,a] for a in '01'}];F=[{'0':[0,'1'],'1':[0,'0']}]
G=[{str(x):[x,str(x^s)] for x in(0,1)} for s in(0,1)];P=[{str(x):[x^s,str(x^s)] for x in(0,1)} for s in(0,1)]
W=[format(i,'0%db'%N) for i in range(U)]
def tab(m):return bytes(int(run(m,w),2) for w in W)
def comp(a,b):return a.translate(b)   # primero a, luego b
base={'flip':(F,tab(F)),'gray':(G,tab(G)),'pxor':(P,tab(P))}
ch={tab(I):[]};fr=list(ch)
for _ in range(2):
    n=[]
    for t in fr:
        for m,s in base.values():
            u=comp(t,s)
            if u not in ch:ch[u]=ch[t]+[m];n.append(u)
    fr=n
print('cadenas H91 en flujo distintas de hasta 2 pasos:',len(ch))
names=list(L);M={n:L[n]['model'] for n in names};T={n:tab(M[n]) for n in names}
by={}
for n in names:by.setdefault(T[n],[]).append(n)
par={n:n for n in names}
def find(x):
    while par[x]!=x:x=par[x]
    return x
C1=[(t,c) for t,c in ch.items() if len(c)<=(1 if len(sys.argv)<3 else int(sys.argv[2]))]
seen={};uni=0
for n in names:
    for a,ca in C1:
        ta=comp(a,T[n])
        for b,cb in C1:
            u=comp(ta,b);k=ca+[M[n]]+cb
            for n2,k2 in seen.get(u,[]):
                if find(n2)!=find(n) and igual(k,k2):par[find(n)]=find(n2);uni+=1
            seen.setdefault(u,[]).append((n,k))
cl=Counter(find(n) for n in names);print('instrucciones',len(names),'clases salvo H91 delante/detras',len(cl),'tamanos',dict(sorted(Counter(cl.values()).items())))
print('estados por instruccion',dict(sorted(Counter(len(m) for m in M.values()).items())))
red=set();ej=None
for x in names:
    for a,ca in C1:
        ta=comp(T[x],a)
        for y in names:
            u=comp(ta,T[y])
            for z in by.get(u,[]):
                if z not in(x,y) and z not in red and igual([M[x]]+ca+[M[y]],[M[z]]):red.add(z);ej=(x,len(ca),y,z)
print('instrucciones que son dos de las otras encadenadas (con 0-1 operacion H91 en medio):',len(red),ej)
