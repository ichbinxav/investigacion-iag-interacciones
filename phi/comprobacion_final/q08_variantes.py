"""Q08 con sus mismos numeros de partida, cambiando solo el orden de las filas antes de elegir las 15 medidas.
Hay muchas filas empatadas: que 15 salen depende de la maquina. Cuantas veces gana el selector en los tres presupuestos?"""
import numpy as np, sys
from scipy.linalg import qr, expm
from itertools import product
I=np.eye(2);X=np.array([[0,1],[1,0]]);Y=np.array([[0,-1j],[1j,0]]);Z=np.diag([1,-1]);p=[I,X,Y,Z]
P=[np.kron(a,b) for a,b in product(p,repeat=2)][1:]
st=[(I+s*a)/2 for a in p[1:] for s in [-1,1]]; R=np.array([np.kron(a,b) for a,b in product(st,repeat=2)]); PA=np.array(P)
A=np.array([[np.trace(r@(1j*(h@o-o@h))).real for h in P] for r in R for o in P])
def corre(perm,semilla):
    rng=np.random.default_rng(semilla); _,_,i=qr(A[perm].T,pivoting=True); idx=perm[i[:15]]; sal=[]
    for shots in (1000,10000,100000):
        er=[[],[]]; ok=[0,0]
        for _ in range(50):
            c=np.zeros(15);act=rng.choice(15,3,replace=False);c[act]=rng.choice([-1,1],3)*rng.uniform(.5,1,3)
            U=expm(-1j*np.tensordot(c,PA,1)*.05);V=U.conj().T
            ep=np.einsum('rij,oji->ro',U@R@V,PA).real.ravel();em=np.einsum('rij,oji->ro',V@R@U,PA).real.ravel()
            for j,ix in enumerate([idx,np.arange(540)]):
                N=shots*15//len(ix);a=2*rng.binomial(N,np.clip((1+ep[ix])/2,0,1))/N-1;b=2*rng.binomial(N,np.clip((1+em[ix])/2,0,1))/N-1
                e=np.linalg.lstsq(A[ix],(a-b)/.1,rcond=None)[0];er[j].append(np.linalg.norm(e-c)/np.linalg.norm(c));ok[j]+=set(np.argsort(abs(e))[-3:])==set(act)
        sal.append((np.median(er[0]),np.median(er[1]),ok[0],ok[1]))
    return sal
T=[corre(np.arange(540) if k==0 else np.random.default_rng(900+k).permutation(540),42) for k in range(24)]
print('tal cual:',[(round(a,4),round(b,4),c,d) for a,b,c,d in T[0]])
g=np.array([[a<b for a,b,_,_ in t] for t in T]); r=np.array([[a/b for a,b,_,_ in t] for t in T])
print('gana en los tres presupuestos:',int(g.all(1).sum()),'de',len(T),'| por presupuesto:',g.sum(0).tolist())
print('error del selector / error de medir todo, mediana por presupuesto:',np.round(np.median(r,0),3).tolist())
print('conjuntos correctos de 150, selector: de',min(sum(x[2] for x in t) for t in T),'a',max(sum(x[2] for x in t) for t in T))
