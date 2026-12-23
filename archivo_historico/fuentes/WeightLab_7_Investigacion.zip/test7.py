"""Verificación sintética de Teoria7.md. Python 3.10+ y biblioteca estándar.

Ejecutar python -B -S test7.py. No lee ni escribe archivos. No usa modelos.
Se enumeran las asignaciones pequeñas para contrastar las cotas.
"""
from itertools import product, combinations
from math import exp, fsum, log, cosh, inf, isclose
from random import Random

TOL = 1e-10


def soft(x):
    v = [exp(a - max(x)) for a in x]
    s = fsum(v)
    return [a / s for a in v]


def dot(x, y):
    return fsum(a*b for a,b in zip(x,y))


def score(C, a):
    return fsum(c[j] for c,j in zip(C,a))


def kl(p, q):
    return fsum(x*log(x/y) for x,y in zip(p,q))


def sweep(A, D):
    """min_a log(sum_g A[g,a_g]) - sum_g D[g,a_g] en el producto.

    Referencia corta. Recalcula la mejor recta en cada intervalo.
    A debe ser estrictamente positiva. D admite costes lineales arbitrarios.
    """
    cuts = {0.0,inf}
    for x,y in zip(A,D):
        for i,j in combinations(range(len(x)),2):
            if x[i] == x[j]:
                continue
            u = (y[i] - y[j]) / (x[i] - x[j])
            if u > 0.0:
                cuts.add(u)
    cuts = sorted(cuts)
    best = (inf,None)
    for low,high in zip(cuts,cuts[1:]):
        mid = low+max(1.0,low) if high == inf else (low+high)*0.5
        a = tuple(min(range(len(x)), key=lambda j: mid*x[j]-y[j]) for x,y in zip(A,D))
        s = score(A,a)
        u = max(low,min(1/s,high))
        val = u*s-log(u)-1-score(D,a)
        best = min(best,(val,a))
    return best


def choose(C, costs, budget):
    """Mochila discreta exacta salvo aritmética de los beneficios."""
    states = {0:(0.,())}
    for row,cs in zip(C,costs):
        nxt = {}
        for used,(loss,partial) in states.items():
            for j,(s,d) in enumerate(zip(row,cs)):
                if used+d <= budget:
                    old = nxt.get(used+d,(inf,()))
                    nxt[used+d] = min(old,(loss+s,partial+(j,)))
        states = nxt
    return min(states.values())


def strict_example():
    """Una rejilla que demuestra una mejora estricta sobre el dual continuo."""
    # Logits (a, 0), a in {-1,1}. Objetivo uniforme. Centro a=0.
    A = [[0.5*exp(-1),0.5*exp(1)],[0.5]]
    D = [[-0.5,0.5],[0.]]
    opt,_ = sweep(A,D)
    assert abs(opt-log(cosh(0.5))) < TOL and opt > 0
    # Invariancia ante desplazamiento común y rectas idénticas.
    v,_ = sweep([[0.5,0.5],[0.5]],[[0.,0.],[0.]])
    assert abs(v)<TOL
    return opt


def trial(seed):
    R=Random(seed)
    m,T=5,4
    G=range(m)
    J=range(3)
    steps=[0.78,1.0,1.22]
    costs=[[2+R.randrange(1,4),2,2+R.randrange(1,4)] for _ in G]
    B=2*m+R.randrange(3,10)
    all_a=list(product(J,repeat=m))
    feasible=[a for a in all_a if score(costs,a)<=B]
    P=[soft([R.gauss(0,1.5) for i in G]) for t in range(T)]
    # Cada opción escala el logit de una fila. Los términos independientes
    # permiten también probar desplazamientos aditivos con otra pendiente.
    base=[[R.gauss(0,.35) for i in G] for _ in range(T)]
    X=[[log(p[i]) - base[t][i] + R.gauss(0,.3) for i in G]
       for t,p in enumerate(P)]
    w=[R.random()+.1 for _ in range(T)]
    w=[a/fsum(w) for a in w]

    def qs(c):
        return [soft([b+x*v for b,x,v in zip(row,y,c)]) for row,y in zip(base,X)]

    def fv(c):
        return dot(w,[kl(p,q) for p,q in zip(P,qs(c))])

    def grad(c):
        q=qs(c)
        return [fsum(w[t]*X[t][i]*(q[t][i]-P[t][i]) for t in range(T)) for i in G]

    def vec(a):
        return [steps[j] for j in a]

    def linear(d):
        return choose([[s*x for s in steps] for x in d],costs,B)

    F={a:fv(vec(a)) for a in all_a}
    opt=min(F[a] for a in feasible)
    # Frank-Wolfe con búsqueda sobre el segmento. Se conserva la mezcla factible.
    start=tuple(1 for _ in G)
    weights={start:1.0}
    c=vec(start)
    for _ in range(14):
        d=grad(c)
        value,point=linear(d)
        if dot(d,c)-value<1e-12:
            break
        direction=[x-y for x,y in zip(vec(point),c)]
        lo,hi=0.,1.
        for _ in range(22):
            mid=(lo+hi)/2
            if dot(grad([x+mid*z for x,z in zip(c,direction)]),direction)<0:
                lo=mid
            else:
                hi=mid
        c=[x+hi*z for x,z in zip(c,direction)]
        weights={a:z*(1-hi) for a,z in weights.items()}
        weights[point]=weights.get(point,0)+hi
    assert all(abs(c[i]-fsum(wa*steps[a[i]] for a,wa in weights.items()))<TOL for i in G)

    f0=fv(c)
    d=grad(c)
    Q=qs(c)
    linear_min=linear(d)[0]-dot(c,d)
    lower=f0+linear_min
    assert lower<=opt+TOL
    # Dual entrópico evaluado de modo independiente.
    H=lambda p: -dot(p,list(map(log,p)))
    dual=linear(d)[0]+fsum(wt*(H(q)-H(p)+dot([x-y for x,y in zip(q,p)],b))
                            for p,q,b,wt in zip(P,Q,base,w))
    assert abs(dual-lower)<TOL
    # Un segundo dual en r independiente del alumno debe seguir siendo válido.
    RR=[soft([R.gauss(0,1) for i in G]) for _ in range(T)]
    L=linear([fsum(w[t]*X[t][i]*(RR[t][i]-P[t][i]) for t in range(T)) for i in G])[0]
    L+=fsum(wt*(H(r)-H(p)+dot([x-y for x,y in zip(r,p)],b))
            for p,r,b,wt in zip(P,RR,base,w))
    assert L<=opt+TOL
    upper_table=[[0.]*3 for _ in G]
    support=[[d[i]*(steps[j]-c[i]) for j in J] for i in G]
    tight=lower
    upper_base=stochastic=coarse=f0
    max_error=0.
    for t,(q,p,x,wt) in enumerate(zip(Q,P,X,w)):
        diff=[[x[i]*(steps[j]-c[i]) for j in J] for i in G]
        A=[[q[i]*exp(z) for z in diff[i]] for i in G]
        D=[[q[i]*z for z in diff[i]] for i in G]
        residual=[log(score(A,a))-score(D,a) for a in all_a]
        omega,which=sweep(A,D)
        assert abs(omega-min(residual))<TOL and omega>=-TOL
        assert abs(omega-(log(score(A,which))-score(D,which)))<TOL
        tight+=wt*omega
        # Perturbación lineal arbitraria. Comprueba el oráculo del dual de consenso.
        D2=[[v+R.gauss(0,.2) for v in row] for row in D]
        exact=min(log(score(A,a))-score(D2,a) for a in all_a)
        assert abs(sweep(A,D2)[0]-exact)<TOL
        # Cota por fila ancla.
        k=max(G,key=q.__getitem__)
        alpha=q[k]
        phi=lambda z:log(alpha+(1-alpha)*exp(z))-(1-alpha)*z
        penalty=[[q[i]/(1-alpha)*min(phi(v-u) for u in diff[k]) if i!=k else 0.
                  for v in diff[i]] for i in G]
        for a,res in zip(all_a,residual):
            assert score(penalty,a)<=res+TOL
        for i in G:
            for j in J:
                support[i][j]+=wt*penalty[i][j]
        rho=fsum(wa*score(A,a) for a,wa in weights.items())
        upper_base+=wt*(log(rho)-1)
        stochastic+=wt*log(rho)
        coarse+=wt*max((max(row)-min(row))**2 for row in diff)/8
        for i in G:
            for j in J:
                upper_table[i][j]+=wt*(A[i][j]/rho-p[i]*diff[i][j])

    for a in all_a:
        y=vec(a)
        direct=f0+dot(d,[s-v for s,v in zip(y,c)])+dot(w,[kl(r,q) for r,q in zip(Q,qs(y))])
        max_error=max(max_error,abs(direct-F[a]))
        assert direct<=upper_base+score(upper_table,a)+TOL
    assert max_error<TOL
    anchor=f0+choose(support,costs,B)[0]
    assert lower-TOL<=min(anchor,tight) and max(anchor,tight)<=opt+TOL
    ub,chosen=choose(upper_table,costs,B)
    ub+=upper_base
    assert opt<=F[chosen]+TOL and F[chosen]<=ub+TOL and ub<=stochastic+TOL
    assert stochastic<=coarse+TOL
    # Identidad más apretada del redondeo por mezcla frente a la cota logarítmica.
    assert abs(upper_base+fsum(z*score(upper_table,a) for a,z in weights.items())-stochastic)<TOL
    return len(feasible),max_error,lower,anchor,tight,opt,F[chosen],ub,stochastic,coarse


if __name__=="__main__":
    print("Ejemplo, dual continuo = 0, cota discreta = óptimo =",strict_example())
    rows=[trial(i) for i in range(40)]
    print("Casos, asignaciones factibles, error máximo de identidad:",
          len(rows),sum(r[0] for r in rows),max(r[1] for r in rows))
    print("Mejora estricta sobre el dual evaluado, ancla y barrido:",
          sum(r[3]>r[2]+TOL for r in rows),sum(r[4]>r[2]+TOL for r in rows))
    print("Redondeo constructivo óptimo por enumeración:",
          sum(r[6]<=r[5]+TOL for r in rows))
    print("Mayor brecha real del redondeo:",max(r[6]-r[5] for r in rows))
    print("Semilla 0 (n, error, dual, ancla, barrido, óptimo, candidato, tangente, esperanza, Hoeffding):")
    print(rows[0])
