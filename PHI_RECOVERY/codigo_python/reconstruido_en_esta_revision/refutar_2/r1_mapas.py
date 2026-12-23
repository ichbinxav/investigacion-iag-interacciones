"""Refutacion 1: mapas afines (PHI-41/42, 49) y desde cuantos problemas compensa el mapa. Codigo propio (estados como enteros, por capas)."""
import numpy as np, random
OPS=[(1,1),(2,0),(3,0)]; MAC=[(9,0),(4,0),(2,2)]
def capas(p,ops):
    """BFS sobre pares (a,b). Devuelve longitud, orden de extraccion y nº de aplicacion en que se genera cada estado"""
    L={(1,0):0}; ext={}; gen={(1,0):0}; cola=[(1,0)]; n=0; i=0
    while i<len(cola):
        s=cola[i]; ext[s]=i; i+=1
        for u,v in ops:
            n+=1; t=(u*s[0]%p,(u*s[1]+v)%p)
            if t not in L: L[t]=L[s]+1; gen[t]=n; cola.append(t)
    return L,ext,gen,n
def bidi(p,t):
    if t==(1,0): return 0,0
    inv=[(pow(u,-1,p),-v*pow(u,-1,p)%p) for u,v in OPS]; V=[{(1,0):0},{t:0}]; F=[[(1,0)],[t]]; prof=[0,0]; n=0; mejor=10**9
    while mejor>prof[0]+prof[1]:
        k=0 if len(F[0])<=len(F[1]) else 1; N=[]
        for s in F[k]:
            for u,v in (OPS if k==0 else inv):
                n+=1; q=(u*s[0]%p,(u*s[1]+v)%p)
                if q not in V[k]:
                    V[k][q]=prof[k]+1; N.append(q)
                    if q in V[1-k]: mejor=min(mejor,prof[k]+1+V[1-k][q])
        F[k]=N; prof[k]+=1
    return mejor,n
R=random.Random(5); tot_ext=tot_gen=0; print("mundo | mapa | desde cero por problema (parar al extraer / al generar) | bidireccional | compensa desde ... problemas EN ESE MUNDO")
SB=SM=0
for p in (31,43,61):
    L,ext,gen,n=capas(p,OPS); est=list(L)
    me=3*np.mean(list(ext.values())); mg=np.mean(list(gen.values())); T=[R.choice(est) for _ in range(400)]; b=[]
    for t in T:
        d,c=bidi(p,t); assert d==L[t]; b.append(c)
    tot_ext+=200*me; tot_gen+=200*mg; SB+=200*np.mean(b); SM+=n
    print(f"  p={p}: {n} | {me:.0f} / {mg:.0f} | {np.mean(b):.0f} | {n/me:.1f} frente a cero, {n/np.mean(b):.1f} frente a bidireccional")
print(f"600 problemas en 3 mundos: extraer {tot_ext:.0f}, generar {tot_gen:.0f} (documento 1.934.913: {100*(1934913/tot_ext-1):+.1f} % y {100*(1934913/tot_gen-1):+.1f} %)")
print(f"umbral mezclando los 3 mundos: {SM/((tot_ext)/600):.1f} y {SM/(SB/600):.1f} problemas EN TOTAL, repartidos entre los tres mundos")
print("longitudes: 200 por mundo")
for nom,o in (("base",OPS),("+3 macros",OPS+MAC),("+9x",OPS+MAC[:1]),("+4x",OPS+MAC[1:2]),("+2x+2",OPS+MAC[2:])):
    m=v=0
    for p in (31,43,61): x=np.array(list(capas(p,o)[0].values())); m+=200*x.mean(); v+=200*x.var()
    print(f"  {nom}: {m:.0f} ± {v**.5:.0f}")
print("== macros con objetivos NO uniformes: programas de 2 o 3 piezas hechas con las macros (familia con estructura), p=61 y 1009, parar al generar el objetivo")
def busca(p,ops,t,tope=400000):
    if t==(1,0): return 0
    vis={(1,0)}; F=[(1,0)]; n=0
    while F:
        N=[]
        for s in F:
            for u,v in ops:
                n+=1; q=(u*s[0]%p,(u*s[1]+v)%p)
                if q==t: return n
                if q not in vis: vis.add(q); N.append(q)
        F=N
        if n>tope: return n
for p in (61,1009):
    for k in (2,3,4):
        a=b=0; M=60
        for _ in range(M):
            s=(1,0)
            for _ in range(k): u,v=R.choice(MAC); s=(u*s[0]%p,(u*s[1]+v)%p)
            a+=busca(p,OPS,s); b+=busca(p,OPS+MAC,s)
        c=d=0
        for _ in range(M if p==61 else 12):
            s=(R.randrange(1,p),R.randrange(p)); c+=busca(p,OPS,s); d+=busca(p,OPS+MAC,s)
        print(f"  p={p}, {k} macros seguidas: sin macros {a/M:.0f}, con macros {b/M:.0f} ({100*(b/a-1):+.0f} %) | objetivos uniformes: {100*(d/c-1):+.0f} %",flush=True)
