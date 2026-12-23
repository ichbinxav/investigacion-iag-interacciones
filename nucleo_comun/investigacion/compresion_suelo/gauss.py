"""Error en gaussiana pura de tres rejillas y distancia en bits a R(D). Escala elegida en una muestra y juzgada en otra."""
import ctypes as C,numpy as np,pathlib,json,time
B=pathlib.Path(__file__).resolve().parents[3];N=B/'exl3_05B/revision/nuestro';t0=time.time()
E=C.CDLL(str(N/'libemula.so'));E.teselas.argtypes=[C.c_void_p,C.c_void_p,C.c_long,C.c_int];E.tabla.argtypes=[C.c_void_p];E.prepara()
L=C.CDLL(str(N/'liblargo.so')).largo;L.restype=C.c_double;L.argtypes=[C.c_void_p,C.c_long,C.c_int,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_float]
T=np.empty(65536,'f');E.tabla(T.ctypes.data);Z=np.load(B/'compensacion_05B/estados64/tablas64.npz');g=np.random.default_rng(2026)
F=open('gauss.jsonl','a')
def sal(**k):
    k['bits_hasta_limite']=round(.5*np.log2(k['ecm']*4**k['b']),4);print(k,round(time.time()-t0),flush=True);F.write(json.dumps(k)+'\n');F.flush()
def exl(x,b,s):y=np.empty_like(x);xx=np.ascontiguousarray(x*s,'f');E.teselas(xx.ctypes.data,y.ctypes.data,len(x),b);return float(np.square(y/s-x).mean())
def lar(x,n,b,v,sh,t,s):x=np.ascontiguousarray(x,'f').ravel();x=x[:len(x)//n*n];return L(x.ctypes.data,len(x)//n,n,b,v,sh,t.ctypes.data,s)
aj=g.standard_normal((40,256)).astype('f');pr=g.standard_normal((160,256)).astype('f')
for b in(2,3,4):
    s=min((1.05,1.15,1.24,1.32),key=lambda q:exl(aj,b,q));sal(b=b,metodo='EXL3 emulado, tesela 256',ecm=exl(pr,b,s),escala=s)
    t=np.ascontiguousarray(Z[f'b{b}_v6'],'f');x=g.standard_normal((2000,128)).astype('f');s=min((.94,.97,1.,1.03),key=lambda q:lar(x[:500],128,b,6,1,t,q));sal(b=b,metodo='64 estados, 128, escala fija',ecm=lar(x[500:],128,b,6,1,t,s),escala=s)
