"""Coste con f fallos en los dos triangulos (6 canales), por enumeracion: comprueba la cifra 'Con f=2 el coste es 10'.
Abajo: el adversario de los dos mundos contra TODAS las listas de preguntas (si tras n rondas siempre quedan dos mundos, Q>n).
Arriba: la cancelacion contra TODOS los patrones de fallo (mundo verdadero 0; basta por simetria), peor numero de rondas."""
import itertools as it
Q=[3,5,6,24,40,48]; M=range(64)
def cobertura(r):
    V={(0,)*6}; n=0
    while (r,)*6 not in V: V={tuple(min(r,v+(q>>i&1)) for i,v in enumerate(s)) for s in V for q in Q}; n+=1
    return n
def abajo(f):
    # estado: contradicciones por mundo (tope f+1), observaciones por canal (tope f+1), canal i (None antes de t), mentiras usadas
    E={((0,)*64,(0,)*6,None,0)}; n=0
    while 1:
        S=set()
        for c,o,i,k in E:
            for q in Q:
                o2=tuple(min(f+1,a+(q>>j&1)) for j,a in enumerate(o)); i2=i
                if i is None and min(o2)==f+1: i2=next(j for j in range(6) if o[j]==f and q>>j&1)
                miente=i2 is not None and k<f; y=(1<<i2)&q if miente else 0
                S.add((tuple(min(f+1,a+((x&q)!=y)) for x,a in enumerate(c)),o2,i2,k+miente))
        n+=1; E={e for e in S if sum(a<=f for a in e[0])>1}
        if len(E)<len(S): return n   # con n rondas alguna lista deja un solo mundo; con n-1 ninguna
def arriba(f):
    plan=[]; r=f+1
    for g in (0,3): plan+=[Q[g+j%3] for j in range(3*(r//2))]+([Q[g],Q[g+1]] if r%2 else [])
    assert all(sum(q>>i&1 for q in plan)>=r for i in range(6)); peor=0; casos=0
    def sigue(h,cola,b,n):
        nonlocal peor,casos
        if cola:
            q=cola[0]
            for y in range(64):
                if y&~q or (y and not b): continue
                sigue(h+[(q,y)],cola[1:],b-(y>0),n+1)
            return
        for a,c in it.combinations(range(len(h)),2):
            if (h[a][1]^h[c][1])&h[a][0]&h[c][0]: return sigue([x for j,x in enumerate(h) if j not in(a,c)],[h[a][0]],b,n)
        assert not any(y for _,y in h); peor=max(peor,n); casos+=1
    sigue([],plan,f,0); return peor,casos
for f in range(3):
    print('f',f,'C',cobertura(f+1),'| minimo por enumeracion',abajo(f),'| peor caso de la cancelacion, transcripciones',arriba(f),'| C+f',cobertura(f+1)+f,'| atajo',3*(f+1)+f,flush=True)
