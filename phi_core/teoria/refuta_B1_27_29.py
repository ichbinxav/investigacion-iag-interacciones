"""Refutador B1. Programa propio para 27 (contar) y 29 (sin tocar)."""
import itertools as I
def bolsa(w):
    h=0; o=[1]
    for u in w: h=h+1 if u=='+' else max(0,h-1); o.append(int(h==0))
    return o
def corre(m,w):
    M,S,v=m; s=0; o=[v[0]]
    for u in w: s=(M if u=='+' else S)[s]; o.append(v[s])
    return o
def maquinas(K):
    for M in I.product(range(K),repeat=K):
        for S in I.product(range(K),repeat=K):
            for r in I.product((0,1),repeat=K-1): yield M,S,(1,)+r
# T1, K=2 y 3: palabras de largo <=2K que ninguna maquina de K casillas reproduce
for K in (2,3):
    W=[''.join(p) for L in range(1,2*K+1) for p in I.product('+-',repeat=L)]; viv=[(w,bolsa(w)) for w in W]
    for m in maquinas(K): viv=[(w,o) for w,o in viv if corre(m,w)!=o]
    print('27 T1 K',K,'agotadoras',[w for w,_ in viv])
# T2, n=2: con montes 1 y 2, que queda libre?
n=2; montes=[('+'*m+'-'*m,bolsa('+'*m+'-'*m)) for m in (1,2)]; ok=[m for m in maquinas(3) if all(corre(m,w)==o for w,o in montes)]
def cuenta(m,cero):
    M,S,v=m; c=[0]
    for _ in range(n): c.append(M[c[-1]])
    return len(set(c))==n+1 and all(S[c[i]]==c[i-1] for i in range(1,n+1)) and (not cero or S[0]==0)
print('27 T2 n=2: maquinas compatibles',len(ok),'| todas cuentan 0..n:',all(cuenta(m,0) for m in ok),'| de ellas vacia-"-" bien (sigue vacia):',sum(cuenta(m,1) for m in ok))
mal=next(m for m in ok if not cuenta(m,1)); print('   ejemplo que pasa los montes y falla en "-" con la bolsa vacia:',mal,'palabra "-": mundo',bolsa('-'),'maquina',corre(mal,'-'))
# 29 T1 con r=0: K=2, dos pasos. v tras el primer mando =0; tras el segundo = numero del primer mando
tab={h+(a,):(0 if not h else h[0]) for h in [(),(0,),(1,)] for a in (0,1)}
gem=all(tab[h+(0,)]==tab[h+(1,)] for h in [(),(0,),(1,)])
print('29 T1 r=0: los dos mandos son gemelos',gem,'-> el teorema da 1 tic compatible; pero sin que ningun mando altere nada, tras (0,x) y (1,x) deberia verse lo mismo y se ve',tab[0,0],tab[1,0])
# 29 T1 reparado: la historia no la escribe el mando (la alterarian los K), sino K banderas, cada una alterada por un solo mando
import random
r=random.Random(1); fallos=0; peor=0
for _ in range(300):
    K=r.randint(2,5); P=3; H=[h for L in range(P) for h in I.product(range(K),repeat=L)]
    f=[{h:r.randrange(2) for h in H} for _ in range(3)]; cl=[r.randrange(3) for _ in range(K)]; c=f[r.choice(cl)]; quien={}
    for w in I.product(range(K),repeat=P):
        hist=(); band=[0]*K; v=None
        for i,a in enumerate(w):
            hist=hist+tuple(j for j in range(K) if band[j]); band=[0]*K; v=c[hist]      # tic
            y=f[cl[a]][hist]
            if y!=v: quien.setdefault('v',set()).add(a)
            v=y; band[a]=1; quien.setdefault(a,set()).add(a)
            fallos+= v!=f[cl[a]][w[:i]]
    peor=max(peor,max(len(q) for k,q in quien.items() if k!='v')); fallos+=len(quien.get('v',()))>sum(f[x] is not c for x in cl)
print('29 T1 construccion corregida (r>=1): fallos',fallos,'mandos que alteran cada bandera, maximo',peor)
