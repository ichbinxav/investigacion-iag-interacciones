"""Correlacion entre columnas con contraccion hasta 0,95, elegida en filas aparte de las que juzgan. Y un codec: vuelta y entropia en una capa."""
import numpy as np,json,time,sys,os,ctypes as C
from safetensors import safe_open
t0=time.time();F=open('comprueba3.txt','w')
def di(*a): print(*a,flush=True);print(*a,file=F,flush=True)
st=safe_open('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/model.safetensors',framework='pt');g=np.random.default_rng(5);T=[]
for L in(0,6,12,18,23):
  for p in('gate_proj','up_proj','down_proj'):
    W=st.get_tensor(f'model.layers.{L}.mlp.{p}.weight').float().numpy()
    if W.shape[0]<W.shape[1]:W=W.T
    m,n=W.shape;o=g.permutation(m);A,V,J=W[o[:m//2]],W[o[m//2:3*m//4]],W[o[3*m//4:]];sc=np.sqrt((A**2).mean(0));N=lambda X:(lambda Y:Y/np.sqrt((Y**2).mean(1,keepdims=True)))(X/sc);A,V,J=map(N,(A,V,J))
    w,Q=np.linalg.eigh(A.T@A/len(A));v2=((V@Q)**2).mean(0);j2=((J@Q)**2).mean(0);f=lambda x,s:float((.5*np.log2(np.e)*(x.mean()-(x/((1-s)*w+s)).mean())-.5*np.log2((1-s)*w+s).mean()))
    S=(.2,.4,.6,.7,.8,.9,.95);b=max(S,key=lambda s:f(v2,s));T.append(f(j2,b));di(L,p,'con 0,4:',round(f(j2,.4),4),'| elegida',b,'ganancia',round(T[-1],4),round(time.time()-t0,1))
di('rango',min(T),max(T),'media',np.mean(T))
I=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/compresion_sinperdida';sys.dont_write_bytecode=True;sys.path.insert(0,I);from st import *
K=C.CDLL(I+'/codec.so');P=C.c_void_p;q=C.c_int64;K.enc.restype=q;K.enc.argtypes=[P,q,q,C.c_int,P,P];K.dec.argtypes=[P,q,q,C.c_int,P];a=lambda x:x.ctypes.data;f_=ST(GPTQ);buf=np.zeros(4_000_000,np.uint8)
for m in('mlp.up_proj','self_attn.q_proj'):
    w=np.array(f_.raw(f'model.layers.12.{m}.qweight'));n=w.shape[0]*8;O=w.shape[1];b=K.enc(a(w),n,O,1,None,a(buf));r=np.ones_like(w);K.dec(a(buf[:b].copy()) if 0 else a(buf),n,O,1,a(r));h=np.bincount(nib(w).ravel(),minlength=16)/w.size/8;h=h[h>0];di(m,'bits',8*b/(n*O),'entropia',-(h*np.log2(h)).sum(),'vuelta exacta',np.array_equal(w,r))
y=np.array(f_.raw('model.embed_tokens.weight')).ravel();e=(y>>10)&31;di('vocabulario: 3 bits bajos no nulos con exponente>0:',int(((e>0)&(y&7>0)).sum()),'subnormales',float((e==0).mean()))
di(round(time.time()-t0,1))
