"""Busca contraejemplos a la ley del cuarto (version informacion): G <= s2*I/(2*dano).
Cada cambio vale 'a' (malo, prob 1-p) o 'b' (bueno, prob p), independientes. Un experimento con m respuestas si/no, adaptativo
o no, es una funcion de los 2^N mundos en 2^m transcripciones: se enumeran TODAS. s2 = varianza subgaussiana exacta de dos puntos."""
import numpy as np, itertools, math
def proxy(p): return .25 if abs(p-.5)<1e-9 else (1-2*p)/(2*math.log((1-p)/p))
def caso(N, celdas, p, b):
    a=-1.; mu=(1-p)*a+p*b
    if mu>=0: return None
    W=np.array(list(itertools.product([0,1],repeat=N))); P=np.prod(np.where(W==1,p,1-p),1); T=np.where(W==1,b,a)
    s2=proxy(p)*(b-a)**2; var=p*(1-p)*(b-a)**2; n=len(P); tot=celdas**n
    peor=peorv=0.; cuenta=0
    for ini in range(0,tot,65536):
        c=np.arange(ini,min(tot,ini+65536)); D=(c[:,None]//celdas**np.arange(n))%celdas
        G=np.zeros(len(c)); I=np.zeros(len(c)); V=np.zeros(len(c))
        for k in range(celdas):
            Q=(D==k)*P; q=Q.sum(1); S=Q@T; G+=np.maximum(S,0).sum(1); qq=np.where(q>0,q,1); I-=np.where(q>0,q*np.log(qq),0); V+=(S**2/qq[:,None]).sum(1)
        V-=N*mu*mu; ok=I>1e-12
        assert (G[ok]<=s2*I[ok]/(2*-mu)+1e-9).all(), 'CONTRAEJEMPLO'
        assert (G<=V/(4*-mu)+1e-9).all(), 'CONTRAEJEMPLO V'
        peor=max(peor,(G[ok]/(s2*I[ok]/(2*-mu))).max()); peorv=max(peorv,(V/var).max()/math.log2(celdas)); cuenta+=len(c)
    return cuenta,peor,peorv
if __name__=='__main__':
    tot=0
    for N,c in ((1,2),(2,2),(2,4),(3,2),(3,4)):
        M=(0,None); Mv=0; k=0
        for p in (.02,.05,.1,.2,.3,.4,.5,.6,.8):
            for b in (.1,.25,.5,1.,2.,4.,10.,30.):
                r=caso(N,c,p,b)
                if r: k+=r[0]; M=max(M,(r[1],(p,b)),key=lambda z:z[0]); Mv=max(Mv,r[2])
        tot+=k; print(f'N={N} transcripciones={c}: {k} experimentos, 0 contraejemplos, maximo G/cota={M[0]:.3f} en (p,b)={M[1]}, max var.explicada/(respuestas*varianza)={Mv:.3f}',flush=True)
    print('total',tot)
