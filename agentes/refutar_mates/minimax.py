"""Minimax exacto propio. Estado = contradicciones por estado posible (tope f+1)."""
import itertools as it, sys, json, random, time
from functools import lru_cache
sys.setrecursionlimit(100000)
def Q(S,A,f,cost=None):
    S=list(S);n=len(S);cost=cost or [1]*len(A)
    P=[[tuple(x[i] for i in a) for x in S] for a in A]
    memo={}
    def V(st):
        al=[k for k in range(n) if st[k]<=f]
        if len(al)<=1:return 0
        if st in memo:return memo[st]
        b=1e9
        for a in range(len(A)):
            ans={P[a][k] for k in al}
            if len(ans)<2:continue
            w=0
            for r in ans:
                w=max(w,cost[a]+V(tuple(min(f+1,c+(P[a][k]!=r)) for k,c in enumerate(st))))
                if w>=b:break
            b=min(b,w)
        memo[st]=b;return b
    return V((0,)*n)
def C(A,m,r):
    V={(0,)*m};k=0
    while (r,)*m not in V:
        V={tuple(min(r,v+(i in a)) for i,v in enumerate(s)) for s in V for a in A};k+=1
    return k
def star(S,m):
    S=set(S)
    return any(all(any(y!=x and all(y[j]==x[j] for j in range(m) if j!=i) for y in S) for i in range(m)) for x in S)
def fam(m):
    sub=[c for k in range(1,m+1) for c in it.combinations(range(m),k)];out=[]
    def rec(i,cur):
        if i==len(sub):
            if cur and set().union(*cur)==set(range(m)):out.append(list(cur))
            return
        rec(i+1,cur)
        if all(not(set(c)<=set(sub[i]) or set(sub[i])<=set(c)) for c in cur):rec(i+1,cur+[sub[i]])
    rec(0,[]);return out
if __name__=='__main__':
    R={};t=time.time()
    # rondas, S completo y S con estrella, y cota superior para todo S
    n=bad=0
    for m,al in((1,2),(2,2),(3,2),(2,3)):
        for A in fam(m):
            for f in(0,1,2):
                if al**m>8 and f==2:continue
                S=list(it.product(range(al),repeat=m));n+=1;bad+=Q(S,A,f)!=C(A,m,f+1)+f
    R['rondas_completo']=[n,bad]
    n=bad=up=0;g=random.Random(1);X3=list(it.product((0,1),repeat=3))
    for A in fam(3):
        for k in range(1,256):
            if g.random()>.25:continue
            S=[x for i,x in enumerate(X3) if k>>i&1]
            for f in(0,1):
                q=Q(S,A,f);c=C(A,3,f+1)+f;up+=q>c
                if star(S,3):n+=1;bad+=q!=c
    R['rondas_S']=dict(con_estrella=n,distintos=bad,superan=up)
    # estrella 1 canal
    for f in(0,1,2):
        A=[(0,),(1,),(2,)];a=[0,0,0];ej=None
        for k in range(1,256):
            S=[x for i,x in enumerate(X3) if k>>i&1];q=Q(S,A,f);mx=q==3*(f+1)+f;s=star(S,3)
            a[0]+=1;a[1]+=mx!=s;a[2]+=q>3*(f+1)+f
            if mx and not s and (ej is None or len(S)<len(ej)):ej=S
        R[f'estrella_f{f}']=dict(conj=a[0],equivalencia_falla=a[1],superan=a[2],ej=ej)
    # no binario estrella 3x3 (511 conjuntos)
    X=list(it.product(range(3),repeat=2));b=n=0
    for f in(1,2):
        for k in range(1,512):
            S=[x for i,x in enumerate(X) if k>>i&1];n+=1;b+=(Q(S,[(0,),(1,)],f)==2*(f+1)+f)!=star(S,2)
    R['estrella_3x3']=[n,b]
    # costes
    def F(c,f):
        c=sorted(c);return (f+1)*sum(c)+f*max(c[l]-sum(c[:l]) for l in range(len(c)))
    n=b=nv=0
    for m in(1,2,3):
        for c in it.combinations_with_replacement(range(1,7),m):
            for f in(0,1,2):
                if m==3 and f==2 and max(c)>4:continue
                S=list(it.product((0,1),repeat=m));q=Q(S,[(i,) for i in range(m)],f,list(c));n+=1;b+=q!=F(c,f);nv+=q!=(f+1)*sum(c)+f*max(c)
    R['costes_completo']=dict(n=n,distintos=b,ingenua_falla=nv)
    n=b=o=sin=0
    for c in((1,2,2),(1,1,3),(2,3,4),(1,2,5)):
        for k in range(1,256):
            S=[x for i,x in enumerate(X3) if k>>i&1];q=Q(S,[(0,),(1,),(2,)],1,list(c));n+=1;o+=q>F(c,1)
            if star(S,3):b+=q!=F(c,1)
            else:sin+=q==F(c,1)
    R['costes_S']=dict(n=n,superan=o,con_estrella_distintos=b,sin_estrella_alcanzan=sin)
    S=[(0,0,0),(0,0,1),(0,1,0),(1,0,1),(1,1,0)];R['caso_122']=Q(S,[(0,),(1,),(2,)],1,[1,2,2]),F((1,2,2),1),star(S,3)
    R['grupo_00_11']=[Q([(0,0),(1,1)],[(0,1)],f) for f in(0,1,2)]
    R['cota_T_ej']=Q([(0,0,0),(0,1,0),(1,0,0),(1,0,1)],[(0,1),(0,2)],1)
    # azar, f=0: coste esperado peor de «orden al azar, parar al quedar un estado» frente al determinista
    from fractions import Fraction as Fr
    def alea(S,m):
        w=0
        for x in S:
            e=Fr(0)
            for p in it.permutations(range(m)):
                k=next(k for k in range(m+1) if sum(all(y[i]==x[i] for i in p[:k]) for y in S)==1);e+=k
            w=max(w,e/6)
        return w
    m=[(alea(S:=[x for i,x in enumerate(X3) if k>>i&1],3),Q(S,[(0,),(1,),(2,)],0),k) for k in range(1,256)]
    mej=[z for z in m if z[0]<z[1]];R['azar_f0']=dict(conjuntos_donde_baja_la_media=len(mej),ej=[str(alea(S:=[(0,0,0),(0,0,1),(0,1,0),(1,0,1),(1,1,0)],3)),Q(S,[(0,),(1,),(2,)],0)],con_estrella=sum(star([x for i,x in enumerate(X3) if z[2]>>i&1],3) for z in mej))
    R['seg']=round(time.time()-t);print(json.dumps(R,indent=1));json.dump(R,open('minimax.json','w'),indent=1)
