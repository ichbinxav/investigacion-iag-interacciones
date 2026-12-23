"""Lee EXL3 publico de Hugging Face en memoria (nunca a disco) y lo descodifica con ref_exl3.c + Hadamard oficial (preapply_had_l, suh, preapply_had_r, svh)."""
import json,struct,time,ctypes as C,pathlib,urllib.request as U,numpy as np
from scipy.linalg import hadamard
from concurrent.futures import ThreadPoolExecutor
REV={3:'e28f3a389e10305348e4bba69e72f60c5c1b79ec',4:'7009334dc77ad71f6a98d942d6df3ec64017f565'}
L=C.CDLL(str(pathlib.Path(__file__).resolve().parent/'libref_exl3.so'));L.reconstruye.argtypes=[C.c_void_p,C.c_void_p]+[C.c_int]*4;L.reconstruye.restype=None
POOL=ThreadPoolExecutor(3);HD=hadamard(128).astype('f')/np.float32(128**.5)
class Remoto:
 def __init__(s,b):
  s.u=f'https://huggingface.co/blockblockblock/Qwen2.5-0.5B-Instruct-exl3-{b}.0bpw/resolve/{REV[b]}/model.safetensors';s.b=b
  n=struct.unpack('<Q',s.r(0,8))[0];s.h=json.loads(s.r(8,8+n));s.o=8+n;s.leido=n+8
 def r(s,a,z):
  for k in range(6):
   try:
    d=U.urlopen(U.Request(s.u,headers={'Range':f'bytes={a}-{z-1}','User-Agent':'python'}),timeout=60).read(z-a+1);assert len(d)==z-a,(len(d),z-a);return d
   except Exception as e:err=e;time.sleep(3*(k+1))
  raise err
 def crudo(s,k):
  e=s.h[k];a,z=e['data_offsets'];d=s.r(s.o+a,s.o+z);s.leido+=len(d);t={'I16':'<i2','F16':'<f2','BF16':'<u2','I32':'<i4','F32':'<f4'}[e['dtype']];return np.frombuffer(d,t).reshape(e['shape'])
 def matriz(s,n):return {t:s.crudo(n+'.'+t) for t in('trellis','suh','svh')}
def interior(T):
 a,b,k=T.shape;T=np.ascontiguousarray(T);o=np.empty((a*16,b*16),'f2');c=np.linspace(0,a,13).astype(int)
 list(POOL.map(lambda t:L.reconstruye(T.ctypes.data,o.ctypes.data,int(t[0]),int(t[1]),b,k//16),zip(c[:-1],c[1:])));return o
def descodifica(g):
 "-> pesos (salidas, entradas) en float32, como el peso original"
 w=interior(g['trellis']).astype('f');k,n=w.shape
 with np.errstate(all='ignore'):
  w=np.einsum('ij,gjn->gin',HD,w.reshape(-1,128,n),optimize=True).reshape(k,n)*g['suh'].astype('f')[:,None]
  w=(w.reshape(k,-1,128)@HD).reshape(k,n)*g['svh'].astype('f')[None]
 assert np.isfinite(w).all();return np.ascontiguousarray(w.T)
def nbytes(g):return sum(v.nbytes for v in g.values())
