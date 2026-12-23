import numpy as np
from scipy.optimize import linprog
g=np.random.default_rng(1); m1=m2=0
def A(p,eta,eps):
    a=0
    for i in np.argsort(eta):
        t=1 if p[i]*eta[i]<=eps else eps/(p[i]*eta[i])
        a+=p[i]*t; eps-=p[i]*eta[i]*t
        if t<1: break
    return a
for _ in range(300):
    n=6;p=g.dirichlet(np.ones(n));eta=g.choice([0,.02,.1,.3,.5],n)*1.;eps=g.uniform(.001,.2)
    r=linprog(-p,A_ub=[p*eta],b_ub=[eps],bounds=(0,1)); m1=max(m1,abs(-r.fun-A(p,eta,eps)))
    # tres etapas: arbol binario, 4 hojas; coste acumulado c0<c1<1
    q=g.dirichlet(np.ones(4)); Y=g.dirichlet(np.ones(2),4)  # P(Y|hoja)
    J=q[:,None]*Y; no=[J.sum(0),J[:2].sum(0),J[2:].sum(0)]
    P=np.array([x.sum() for x in no]); e=np.array([x.min()/x.sum() for x in no]); c=np.array([.1,.4,.4])
    # variables: x0,x1,x2 = masa parada; resto llega al final (coste 1, riesgo 0)
    r=linprog(c-1,A_ub=[e,[P[1]/P[0],1,0],[P[2]/P[0],0,1]],b_ub=[eps,P[1],P[2]],bounds=(0,None)); v=1+r.fun
    r2=[]
    def V(l):
        h=lambda i:P[i]*min(c[i]+l*e[i],1)
        return min(P[0]*(c[0]+l*e[0]),h(1)+h(2))
    # V-l*eps es concava a trozos: maximo en un vertice
    L=[0.]+[(1-c[i])/e[i] for i in (1,2) if e[i]>0]
    for S in ((),(1,),(2,),(1,2)):
        cc=sum(P[i]*(c[i] if i in S else 1) for i in (1,2)); ee=sum(P[i]*e[i] for i in S)
        if e[0]-ee>1e-12: L.append((cc-c[0])/(e[0]-ee))
    m2=max(m2,abs(v-max(V(l)-l*eps for l in L if l>=0)))
print("discrepancia maxima: teorema1 %.1e, teorema2 %.1e"%(m1,m2))
