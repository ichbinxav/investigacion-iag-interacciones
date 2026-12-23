"""Piezas comunes: rutas, tablas, capa en CPU (nucleo.c) y en GPU (nucleo.metal). Q5_K y Q6_K: reimplementacion propia, no llama.cpp."""
import os,sys,ctypes as C,threading,numpy as np
from concurrent.futures import ThreadPoolExecutor
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(os.path.dirname(AQUI)); S28=RAIZ+'/wl28_salida'; MIX=S28+'/mix_337.bin'
V,N=152064,3584; B4,B5,B6=2016,2464,2940; CAB=32+V//8; NM={'mix':337341872,'q5':V*B5,'q6':V*B6}
def mascara(d): return np.unpackbits(np.asarray(d[32:CAB]),bitorder='little').astype(bool)
def tabla(m): return (CAB+np.r_[0,np.where(m,B6,B4).cumsum()[:-1]]|m).astype('u4')
def estados(n=16):   # uno de cada bloque del examen: reparte idiomas
    H=np.load(S28+'/examen_estados.npy',mmap_mode='r'); return np.array(H[np.linspace(100,len(H)-100,n).astype(int)]).astype('f')
class Info(C.Structure): _fields_=[('uuid',C.c_uint8*16),('v',C.c_uint64*40)]
_p=C.CDLL('/usr/lib/libproc.dylib')
def uso():   # huella fisica, residente, pico de huella, instrucciones, ciclos (proc_pid_rusage v4)
    i=Info(); assert _p.proc_pid_rusage(os.getpid(),4,C.byref(i))==0; v=i.v; return dict(huella=v[7],residente=v[6],pico=v[28],instr=v[29],ciclos=v[30])
class T(C.Structure): _fields_=[('d',C.c_void_p),('off',C.c_void_p),('bits',C.c_int),('n',C.c_int),('V',C.c_int),('x',C.c_void_p),('xi',C.c_void_p),('sx',C.c_void_p),('bs',C.c_void_p),('out',C.c_void_p),('sig',C.c_int)]
class CPU:
    def __init__(s,hilos=2): s.L=C.CDLL(AQUI+'/nucleo.dylib'); s.h=hilos; s.ex=ThreadPoolExecutor(hilos-1) if hilos>1 else None; s.y=np.zeros((16,V),'f'); s.xi=np.zeros((16,N),'i1'); s.sx=np.zeros((16,14),'f'); s.bs=np.zeros((16,14,16),'i4')
    def __call__(s,datos,fmt,x,modo='f32',off=None):
        n=len(x); t=T(datos.ctypes.data,off.ctypes.data if fmt=='mix' else None,{'mix':0,'q5':5,'q6':6}[fmt],n,V,x.ctypes.data,s.xi.ctypes.data,s.sx.ctypes.data,s.bs.ctypes.data,s.y.ctypes.data,0)
        if modo=='i8': s.L.redondea(C.c_void_p(x.ctypes.data),n,C.c_void_p(s.xi.ctypes.data),C.c_void_p(s.sx.ctypes.data),C.c_void_p(s.bs.ctypes.data))
        f=getattr(s.L,modo); w=[s.ex.submit(f,C.byref(t)) for _ in range(s.h-1)]; f(C.byref(t)); [k.result() for k in w]; return s.y[:n]
class GPU:
    def __init__(s): import torch; s.t=torch; s.L=torch.mps.compile_shader(open(AQUI+'/nucleo.metal').read()); s.sinc=torch.mps.synchronize
    def carga(s,lee,n,fmt):   # lee(k) entrega k bytes; copia por trozos para no duplicar el archivo
        t=s.t; D=t.empty(n,dtype=t.uint8,device='mps'); cab=b''; a=0
        while a<n:
            u=lee(min(16<<20,n-a)); D[a:a+len(u)]=t.frombuffer(bytearray(u),dtype=t.uint8).to('mps'); s.sinc()
            if a==0: cab=bytes(u[:CAB])
            a+=len(u)
        if fmt!='mix': return D,None,None
        o=tabla(mascara(np.frombuffer(cab,'u1'))); r=np.arange(V,dtype='u4'); k=(o&1).astype(bool); f=lambda q:t.from_numpy(np.stack([r[q],o[q]&~np.uint32(1)],1).astype('i4')).to('mps'); return D,(f(~k),f(k)),o
    def rama(s,o): return s.t.from_numpy(o.astype('i4')).to('mps')
    def __call__(s,Z,fmt,z):   # z: [n,N] en GPU, n=1 o 16
        t,L=s.t,s.L; D,I=Z[0],Z[1]; n=len(z); q='_%d'%n
        y=t.empty(n*V,device='mps'); x=z.reshape(-1) if n==1 else z.T.contiguous(); bs=x if fmt=='q6' else (z.view(n,112,32).sum(2).T.contiguous())
        if fmt=='mix': getattr(L,'m4'+q)(y,x,bs,D,I[0],threads=len(I[0])); getattr(L,'m6'+q)(y,x,bs,D,I[1],threads=len(I[1]))
        elif fmt=='mix_rama': getattr(L,'r'+q)(y,x,bs,D,I,threads=V)
        else: getattr(L,fmt+q)(y,x,bs,D,threads=V)
        return y.view(n,V)
def compartida(nombre,tam=None):   # memoria compartida en RAM (nada en disco); se retira del rastreador para que otro proceso no la borre al salir
    from multiprocessing import shared_memory as sm,resource_tracker as rt
    s=sm.SharedMemory('vsal_'+nombre,create=tam is not None,size=tam or 0); rt.unregister(s._name,'shared_memory'); return s
