"""Codec de 64 estados compensado con la escala barata: en vez de FP16 por grupo de 128, FP16 por fila + FP16 por columna de grupos + kb bits por grupo.
Rejilla, tabla y compensacion son las de compensacion_05B/estados64 (solo se leen). Un hilo. Carga comp.py desde sus copias, sin la carpeta temporal desaparecida."""
import pathlib,ctypes as C,json,struct,numpy as np,scipy.linalg as sl
A=pathlib.Path(__file__).resolve().parent;R=A.parents[1]
def _carga(ruta,cambios,nombre):
 s=ruta.read_text()
 for a,b in cambios:assert s.count(a)==1,(ruta,a);s=s.replace(a,b)
 d={'__file__':str(ruta),'__name__':nombre};exec(compile(s,str(ruta),'exec'),d);import types;m=types.ModuleType(nombre);m.__dict__.update(d);return m
import sys
comp=_carga(R/'compensacion_05B/lib/comp.py',[("AQUI.parent.parent/'cabeza/lib/codec.py'","AQUI.parent.parent/'agentes/reproducibilidad/rescate/cabeza/lib/codec.py'"),('HILOS=3','HILOS=1')],'comp');sys.modules['comp']=comp
K=_carga(R/'compensacion_05B/estados64/comp64.py',[],'comp64')
P,I=C.c_void_p,C.c_int;L=C.CDLL(str(A/'libescala_corta.so'));L.rejillaC.argtypes=[P,P,I,I,I,P,P,P,P,I,P,C.c_float,I];L.rejillaC.restype=None
f16=lambda x:np.asarray(x,'f2').astype('f')
def prepara(H,amort=.01):return None if H is None else comp.ldl([comp.rotarH(np.array(H,'f8'))],amort,propia=True)
def cuantiza(W,b,ud=None,kb=4,paso=.05,refine=3,v=6):
 """kb=16: formato original (FP16 por grupo). Devuelve W reconstruida DESDE LOS BYTES y los bytes."""
 W=np.ascontiguousarray(W,'f');m,n=W.shape;G=n//128;T=K.TB[f'b{b}_v{v}'];Z=comp.rotar(W);O=np.empty((m,G,16*b+2),'u1');E=np.zeros((m,n),'f');fila=f16(np.sqrt(np.square(Z).mean(1)));col=np.zeros(G,'f')
 for g in range(G):
  a,z=g*128,g*128+128;X=Z[:,a:z];Ug,Dg=np.eye(128,dtype='f'),np.ones(128,'f')
  if ud is not None:
   U,D=ud;Ub=U[a:z,a:z]
   if g:X=X+E[:,:a]@np.ascontiguousarray(sl.solve_triangular(Ub.T,U[:a,a:z].T,lower=True,unit_diagonal=True,check_finite=False).T,'f')
   Ug=np.ascontiguousarray(Ub,'f');Dg=np.ascontiguousarray(D[a:z]/D[a:z].mean(),'f')
  X=np.ascontiguousarray(X,'f');r=np.empty((m,128),'f');o=np.empty((m,16*b+2),'u1');ar=(X.ctypes.data,r.ctypes.data,m,b,v,Ug.ctypes.data,Dg.ctypes.data,T.ctypes.data,o.ctypes.data,refine)
  if kb==16:K.L.rejillaS(*ar)
  else:
   col[g]=f16(np.exp(np.mean(np.log(np.sqrt(np.square(X).mean(1))/fila))));base=np.ascontiguousarray(fila*col[g],'f');L.rejillaC(*ar,base.ctypes.data,paso,kb)
  O[:,g]=o;E[:,a:z]=Z[:,a:z]-r
 if kb==16:B=O.tobytes();return K.decodifica(O,b),B
 B=guarda(O,fila,col,kb,paso,b);return lee(B,m,n,b),B
def guarda(O,fila,col,kb,paso,b):
 m,G,_=O.shape;s=O[:,:,:2].copy().view('<f2')[...,0].astype('f');c=(1<<kb)//2;base=fila[:,None]*col[None]
 k=np.rint(np.log(s/base)/paso).astype(int)+c if kb else np.zeros((m,G),int);assert k.min()>=0 and k.max()<1<<kb
 bits=((k.reshape(-1,1)>>np.arange(kb))&1).astype('u1')
 return struct.pack('<fI',paso,kb)+fila.astype('<f2').tobytes()+col.astype('<f2').tobytes()+np.packbits(bits).tobytes()+O[:,:,2:].tobytes()
def lee(B,m,n,b):
 "Decodificador: solo bytes y forma. Monta grupos del formato original y usa el decodificador original."
 G=n//128;paso,kb=struct.unpack('<fI',B[:8]);p=8;fila=np.frombuffer(B,'<f2',m,p).astype('f');p+=2*m;col=np.frombuffer(B,'<f2',G,p).astype('f');p+=2*G;q=(m*G*kb+7)//8;c=(1<<kb)//2
 k=np.unpackbits(np.frombuffer(B,'u1',q,p))[:m*G*kb].reshape(m,G,kb)@(1<<np.arange(kb)) if kb else np.zeros((m,G),int);p+=q
 s=(fila[:,None]*col[None]*np.exp(np.float32(paso)*(k-c).astype('f'))).astype('<f2');O=np.empty((m,G,16*b+2),'u1');O[:,:,:2]=s[...,None].view('u1');O[:,:,2:]=np.frombuffer(B,'u1',-1,p).reshape(m,G,16*b);return K.decodifica(O,b)
# ---- lectura de pesos, tensor a tensor
M='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/model.safetensors'
_f=open(M,'rb');_n=struct.unpack('<Q',_f.read(8))[0];HD=json.loads(_f.read(_n));_m=np.memmap(M,'u1','r')
def crudo(k):e=HD[k];a,z=e['data_offsets'];assert e['dtype']=='BF16';return _m[8+_n+a:8+_n+z].view('<u2').reshape(e['shape'])
def bf(x):return (np.asarray(x).astype('<u4')<<16).view('<f4')
def peso(k):return np.ascontiguousarray(bf(crudo(k)),'f')
def simple(W,Y):return float(np.square(W-Y,dtype='f8').sum()/np.square(W,dtype='f8').sum())
