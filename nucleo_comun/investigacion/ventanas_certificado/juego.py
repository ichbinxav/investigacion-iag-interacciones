import ctypes,sys,time,json,numpy as np
from fractions import Fraction as F
from scipy.optimize import linprog
L=ctypes.CDLL('./juego.so');L.construye.restype=L.mejor.restype=ctypes.c_longlong;L.construye.argtypes=[ctypes.c_int,ctypes.c_longlong]
k,g,lim=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]) # g=0: cociente propio; g=1: con un separador por bloque
t0=time.time();N=L.construye(k,int(6e6));print('k',k,'estados',N,round(time.time()-t0,1),'s',flush=True)
if N<0:sys.exit()
X=2**k;C=[]
for x in range(X):
    s=bin(x)[2:].zfill(k);C.append(s.count('1')+sum(1 for r in s.split('1') if r))
D=np.array(C)+g;esc=10**12
def best(p):
    w=(ctypes.c_longlong*X)(*[int(round(v*esc)) for v in p]);c=(ctypes.c_double*X)();v=L.mejor(w,c);return F(v,sum(int(w[x])*int(D[x]) for x in range(X))),np.array(c[:]),list(w)
rev=[int(bin(x)[2:].zfill(k)[::-1],2) for x in range(X)]
cols=[];p=np.ones(X)/X;lb=F(0);it=0;ub=9;pm=p
while time.time()-t0<lim:
    v,c,w=best(p);it+=1
    if v>lb:lb,bw=v,w;pm=p
    if it>1 and ub-float(lb)<1e-9:break
    cols.append((c+c[rev])/2/D)
    r=linprog([0]*len(cols)+[1],A_ub=np.hstack([np.array(cols).T,-np.ones((X,1))]),b_ub=np.zeros(X),A_eq=[[1]*len(cols)+[0]],b_eq=[1],bounds=[(0,None)]*len(cols)+[(None,None)],method='highs')
    ub=r.fun;q=np.maximum(-r.ineqlin.marginals,0)/D;q=(q+q[rev])/2;q/=q.sum()
    p=q if it%2 else .5*q+.5*pm # suaviza: cualquier p da cota inferior valida
print('it',it,'inferior',float(lb),lb.limit_denominator(5000),'superior(solo LP)',ub,'t',round(time.time()-t0,1))
W=sum(bw);json.dump(dict(k=k,g=g,inferior=float(lb),superior=ub,pesos=bw,N=str(F(lb*sum(b*int(d) for b,d in zip(bw,D)),W)),D=str(F(sum(b*int(d) for b,d in zip(bw,D)),W))),open(f'juego_k{k}_g{g}.json','w'))
