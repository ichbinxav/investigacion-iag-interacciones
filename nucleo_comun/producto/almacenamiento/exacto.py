# Tasa exacta de entrada en perdida (fallos exponenciales independientes, fases fijas, tiempo continuo; tras perder no se repone:
# diferencia de segundo orden con la simulacion). Fragmentos independientes => suma de Bernoullis distintas.
import numpy as np, json, math
def tasa(n,k,lam,x,modo,G=40):
    """lam = fallos esperados por fragmento en T=1; x = periodo. Devuelve perdidas por grupo y por T."""
    r=n-k+1; g,w=np.polynomial.legendre.leggauss(G)
    # por simetria basta un hueco 1/n del periodo si escalonado; el periodo entero si juntos
    if modo=="A": u=(g+1)/2*x; w=w/2; ed=np.repeat(u[:,None],n,1)
    else: u=(g+1)/2*x/n; w=w/2; ed=u[:,None]+np.arange(n)[None]*x/n
    p=-np.expm1(-lam*ed); tot=0
    for i in range(n):
        d=np.zeros((G,r)); d[:,0]=1
        for j in range(n):
            if j!=i:
                e=d*(1-p[:,[j]]); e[:,1:]+=d[:,:-1]*p[:,[j]]; d=e
        tot+=(w*d[:,r-1]*(1-p[:,i])).sum()*lam
    return tot
def lect(n,k,lam,x,modo): return (n+(0 if modo=="A" else n*k*-math.expm1(-lam*x)))/x/n
if __name__=="__main__":
    sal=[]
    for nom,n,k,ls in [("4+1",5,4,(.03,)),("3 copias",3,1,(.09,)),("4+2",6,4,(.05,)),("10+4",14,10,(.06,)),("8+3",11,8,()),("17+3",20,17,())]:
        r=n-k+1
        for lam in ls+(.01,.001,1e-4):
            a=tasa(n,k,lam,1,"A"); c=tasa(n,k,lam,1,"B")/a; lo,hi=1.,3.
            for _ in range(50):
                m=(lo+hi)/2; lo,hi=(m,hi) if tasa(n,k,lam,m,"B")<=a else (lo,m)
            o=dict(caso=nom,r=r,lam=lam,B_A=round(c,4),periodo_igual_perdida=round(lo,4),lecturas_netas=round(lect(n,k,lam,lo,"B"),4),tope_ahorro=round(1-r**(1/(r-1))/math.e,3))
            sal.append(o); print(o)
    json.dump(sal,open("exacto.json","w"),indent=0)
    # suficiencia y minimalidad, por fuerza bruta: el certificado mas pequeño para (k,m)
    from itertools import product,combinations
    for n,k,m in [(3,1,0),(3,1,1),(5,3,0),(6,4,1)]:
        v=[(sum(s)>=k+m,s) for s in product((0,1),repeat=n)]
        for ok,s in v:
            if ok:
                t=next(q for q in range(n+1) for A in combinations(range(n),q) if all(o for o,z in v if all(z[i]==s[i] for i in A)))
                assert t==k+m
    # escalonado: maxima edad del (k+m)-esimo mas reciente = T(k+m)/n
    for n in range(1,15):
        for q in range(1,n+1): assert max(sorted((t-j)%n for j in range(n))[q-1]+1 for t in range(n))==q
    print("certificados minimos y edades: bien")
