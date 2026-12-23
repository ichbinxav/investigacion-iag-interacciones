import ctypes as C,pathlib,numpy as np,scipy.linalg as sl
A=pathlib.Path(__file__).resolve().parent;L=C.CDLL(str(A/'libmotor.so'));P=C.c_void_p;I=C.c_int
L.codifica.argtypes=[P]*5+[I]*5+[P]*3+[I]*3+[C.c_float,I,I,I,P];L.codifica.restype=None;L.tabla_mcg.argtypes=[P]
f4=lambda x:np.ascontiguousarray(x,'f');HD=sl.hadamard(128).astype('f8');HILOS=2
E64=A.parent.parent/'compensacion_05B/estados64'
def mcg():T=np.empty(65536,'f');L.tabla_mcg(T.ctypes.data);return T
def cod(t,b,v,r,T,U=None,D=None,esc=None,ini=None,fb=True,modo=1,ref=3,paso=.08,K=8,cola=0):
 t=f4(t);m,n=t.shape;U=np.eye(n,dtype='f') if U is None else f4(U);D=np.ones(n,'f') if D is None else f4(D);T=f4(T);assert T.size==1<<(v+b)
 rec=np.empty_like(t);c=np.empty((m,n),'u2');esc=np.zeros(m,'f') if esc is None else f4(np.array(esc));ini=np.zeros(m,'i4') if ini is None else np.array(ini,'i4');e0=ini.copy();tara=np.empty((m,2),'f')
 L.codifica(t.ctypes.data,rec.ctypes.data,c.ctypes.data,esc.ctypes.data,ini.ctypes.data,m,n,b,v,r,U.ctypes.data,D.ctypes.data,T.ctypes.data,int(fb),modo,ref,paso,K,cola,HILOS,tara.ctypes.data)
 return rec,c,esc,((ini if cola else e0),ini),tara   # circular: el estado inicial es el final
def decod(c,b,v,r,T,esc,st):
 "decodificador aparte: solo codigos, escala y estado inicial"
 y=np.empty(c.shape,'f');st=st.astype('i8').copy()
 for i in range(c.shape[1]):y[:,i]=T[(st<<b)|c[:,i]];st=((st<<r)|(c[:,i]&((1<<r)-1)))&((1<<v)-1)
 return y*esc[:,None],st
def ldl(H,am):
 H=np.array(H,'f8');n=len(H);H[np.diag_indices(n)]+=am*np.diag(H).mean();F=sl.cholesky(H[::-1,::-1],lower=True)[::-1,::-1];p=np.diag(F).copy();return F/p[None,:],p*p
def aprende(b,v,r,T,x,it=25):
 T=f4(T).copy();h=[];S=1<<v
 for k in range(it):
  y,c,_,(e0,_),_=cod(x,b,v,r,T,esc=np.ones(len(x)),fb=False,modo=0,ref=0);h.append(float(np.square(x-y).mean()));w=np.empty(c.shape,'i8');st=e0.astype('i8')
  for i in range(c.shape[1]):w[:,i]=(st<<b)|c[:,i];st=((st<<r)|(c[:,i]&((1<<r)-1)))&(S-1)
  n=np.bincount(w[:,v:].ravel(),minlength=T.size);s=np.bincount(w[:,v:].ravel(),x[:,v:].ravel().astype('f8'),minlength=T.size);T=f4(np.where(n>2,s/np.maximum(n,1),T))
  if k>5 and h[-2]-h[-1]<2e-4*h[-1]:break
 return T,h
