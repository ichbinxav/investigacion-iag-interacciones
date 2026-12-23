"Fuente gaussiana: error de cada codificador, sin Hessiana. 7 grupos de 128 por fila, semilla 7."
import sys;sys.dont_write_bytecode=True;import pathlib,time,json;A=pathlib.Path(__file__).resolve().parent;sys.path[:0]=[str(A)]
import numpy as np,lib as B
from scipy.special import ndtri
b=int(sys.argv[1]);VS=[int(x) for x in sys.argv[2:]];TB=np.load(B.E64/'tablas64.npz');X=np.random.default_rng(7).normal(size=(600,896)).astype('f');Z=np.random.default_rng(11).normal(size=(4000,128)).astype('f');res=[]
def anota(n,y,bpw):e=float(np.square(X-y).mean()/np.square(X).mean());res.append(dict(b=b,brazo=n,ecm=e,bpw=bpw,En=e*4**(bpw-b)));print(f'{b} bits {n:52s} error {e:.5f}  bpw {bpw:.4f}  a igual tamano {res[-1]["En"]:.5f}  ({res[-1]["En"]/res[0]["En"]:.3f})  {time.time()-T0:.0f} s',flush=True)
T0=time.time()
def filas(v,r,T,modo,cadena,esc=None,ref=3):
 st=np.zeros(len(X),'i4');Y=[]
 for g in range(7):
  y,c,e,(s0,s1),_=B.cod(X[:,g*128:g*128+128],b,v,r,T,esc=esc,ini=st if cadena else None,fb=False,modo=modo,ref=ref);Y.append(y);st=s1
 return np.concatenate(Y,1)
def mejor(v,r,T,cad,m=400,re=np.arange(.5,1.3,.02)):          # escala comun: se elige con datos de entrenamiento
 q=lambda s:np.square(Z[:m]-B.cod(Z[:m],b,v,r,T,esc=np.full(m,s),fb=False,modo=0,ref=0)[0]).mean()
 return min(re/max(T.std(),.1),key=q)
FP=b+16/128;UN=b+16/896;T=TB[f'b{b}_v6'];uno=np.ones(len(X))
anota('comps: 64 est., FP16 por grupo',filas(6,1,T,1,False),FP);anota('64 est., FP16 por grupo, estado encadenado',filas(6,1,T,1,True),FP)
s=mejor(6,1,T,0);anota('64 est., escala comun (FP16 por fila)',filas(6,1,T,0,False,uno*s,0),UN);anota('64 est., escala comun, encadenado',filas(6,1,T,0,True,uno*s,0),UN)
anota('64 est., escala comun, circular',np.concatenate([B.cod(X[:,g*128:g*128+128],b,6,1,T,esc=uno*s,fb=False,modo=0,ref=0,cola=1)[0] for g in range(7)],1),UN)
tab={}
for v in VS:
 q=ndtri((np.arange(2<<b)+.5)/(2<<b));h=[(None,9)]
 g=np.random.default_rng(v);p,c=np.meshgrid(np.arange(1<<v),np.arange(1<<b),indexing='ij');par=lambda x:np.array([bin(i).count('1')&1 for i in x.ravel()]).reshape(x.shape);w=p*2+(c&1)
 for _ in range(12):       # polinomios al azar; el mejor en entrenamiento se afina
  h1,h0=int(g.integers(1,1<<v))*2&((2<<v)-1),int(g.integers(0,1<<(v-1)))*2|1|(1<<v);t=B.f4(q[(c>>1)*4+par(w&h1)+2*par(w&h0)].ravel());y=B.cod(Z[:300],b,v,1,t,esc=np.full(300,1.),fb=False,modo=0,ref=0)[0];e=np.square(Z[:300]-y).mean()
  if e<h[0][1]:h=[(t,e)]
 T,hh=B.aprende(b,v,1,h[0][0],Z[:1500 if v==10 else 3000],12);tab[f'b{b}_v{v}']=T.astype('f2');s=mejor(v,1,T,1);print(v,'tabla',hh[0],hh[-1])
 anota(f'{1<<v} est., FP16 por grupo',filas(v,1,T,1,False),FP);anota(f'{1<<v} est., escala comun, encadenado',filas(v,1,T,0,True,uno*s,0),UN)
if tab:np.savez_compressed(A/f'tablas_b{b}.npz',**tab)
T=B.mcg();v=16-b;s=mejor(v,b,T,0,40,np.arange(.84,1.05,.03));n=60;X=X[:n];uno=uno[:n]
anota('codigo EXL3 (ventana 16), escala comun, encadenado',filas(v,b,T,0,True,uno*s,0),UN)
anota('codigo EXL3, grupo de 128 circular',np.concatenate([B.cod(X[:,g*128:g*128+128],b,v,b,T,esc=uno*s,fb=False,modo=0,ref=0,cola=1)[0] for g in range(7)],1),UN)
y=B.cod(X[:,:768].reshape(-1,256),b,v,b,T,esc=np.full(n*3,s),fb=False,modo=0,ref=0,cola=1)[0];X=X[:,:768].reshape(-1,256);anota('codigo EXL3, tesela de 256 circular',y,b+32/896)
print('limite',4.**-b);json.dump(res,open(A/f'gauss_b{b}_{len(VS)}.json','w'),indent=1)
