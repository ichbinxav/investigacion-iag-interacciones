# Cota superior de XLIV rehecha: mezcla de arboles ordenados sobre simbolos 0..16, potencial h>=0, h(16)=0. B=16.
# pago(T,j,k)=prof(j)-[j>0]-min(d,#si con j<a<=j+1+k); objetivo: E pago <= lam*c(j)+h(k)-h(j).
import numpy as np, json, time, sys
from fractions import Fraction as F
from scipy.optimize import linprog
t0=time.time();B=16;S=range(B+1);c=[1]+[2]*(B-1)+[1];P=[(j,k) for j in S for k in S]
def pagos(T,d):
    out={}
    def baja(l,r,prof,sis,t):   # simbolos l..r
        if l==r:
            for k in S: out[l,k]=prof-(l>0)-(min(d,sum(a<=l+1+k for a in sis)) if l<B else 0)
            return
        a,L,R=t; baja(l,a-1,prof+1,sis+[a],L); baja(a,r,prof+1,sis,R)
    baja(0,B,0,[],T); return out
def mejor(y):
    m=y.sum(1);cs=np.r_[0,np.cumsum(m)];V={};A={}
    cola=np.zeros((B+1,B+2))
    for j in S:
        for a in range(j+1,B+1): cola[j,a]=y[j,max(0,a-j-1):].sum()
    for L in range(0,B+1):
        for l in range(0,B+1-L):
            r=l+L
            if L==0: V[l,r]=0;continue
            b=(9e9,0)
            for a in range(l+1,r+1):
                v=cs[r+1]-cs[l]-cola[l:a,a].sum()+V[l,a-1]+V[a,r]
                if v<b[0]-1e-15:b=(v,a)
            V[l,r],A[l,r]=b
    def ar(l,r): 
        if l==r: return None
        a=A[l,r]; return [a,ar(l,a-1),ar(a,r)]
    return V[0,B]-m[1:].sum(),ar(0,B)
G=10**6;best=-9
T=[mejor(np.ones((17,17))/289)[1]];COL=[]
for it in range(3000):
    
    for t in T[len(COL):]:
        g=pagos(t,99);COL.append([g[p] for p in P])
    M=np.array(COL,float).T;n=len(T)
    A=np.zeros((len(P),n+1+B))   # pesos, lam, h0..h15
    A[:,:n]=M
    for i,(j,k) in enumerate(P):
        A[i,n]=-c[j]
        if j<B:A[i,n+1+j]+=1
        if k<B:A[i,n+1+k]-=1
    z=linprog(np.r_[np.zeros(n),1,np.zeros(B)],A_ub=A,b_ub=np.zeros(len(P)),A_eq=[[1]*n+[0]*(B+1)],b_eq=[1],bounds=[(0,None)]*(n+1+B),method='highs')
    y=np.maximum(-z.ineqlin.marginals,0).reshape(17,17);v,t=mejor(y);best=max(best,v)
    if it%100==0 or v>z.fun-1e-9: print(it,z.fun,v,best,round(time.time()-t0,1),flush=True)
    if v>z.fun-1e-9 or time.time()-t0>40:break
    T.append(t)
w=[F(round(x*G),G) for x in z.x[:n]];w[int(np.argmax(z.x[:n]))]+=1-sum(w);h=[F(round(x*G),G) for x in z.x[n+1:]]+[F(0)]
assert min(w)>=0 and min(h)>=0 and sum(w)==1
us=[(q,t) for q,t in zip(w,T) if q]
json.dump(dict(pesos=[str(q) for q,_ in us],arboles=[t for _,t in us],h=[str(x) for x in h]),open('prefijos.json','w'))
for d in (1,2,3,4,5,6,9,15,20,21,22,23):
    ps=[(q,pagos(t,d)) for q,t in us]
    lam=max((sum(q*p[j,k] for q,p in ps)+h[j]-h[k])/c[j] for j,k in P)
    print('d',d,'lam exacta',lam,float(lam),'exceso %.4f%%'%(100*lam/d),flush=True)
# arbol a mano: raiz 8, luego 1 | 16
def eq(l,r): 
    if l==r:return None
    a=(l+r+1)//2;return [a,eq(l,a-1),eq(a,r)]
H=[8,[1,None,eq(1,7)],[16,eq(8,15),None]]
def pr(l,r,t,q,o):
    if l==r:o[l]=q;return o
    pr(l,t[0]-1,t[1],q+1,o);return pr(t[0],r,t[2],q+1,o)
o=pr(0,16,H,0,{});print('a mano: profundidades',[o[j] for j in S],'max sin otros creditos',max((o[j]-(j>0)-(j<16))/c[j] for j in S))
