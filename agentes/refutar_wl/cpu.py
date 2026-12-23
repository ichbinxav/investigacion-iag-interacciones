# medida CPU propia: mismos nucleos, bytes de relleno para q5/q6 (solo tiempo), maquina menos cargada
import sys,os,time,json,ctypes as C,threading,numpy as np
A=os.path.abspath('.'); V,N=152064,3584
MIX=A+'/../../wl28_salida/mix_337.bin'
mix=np.fromfile(MIX,'u1'); cab=32+V//8; m=np.unpackbits(mix[32:cab],bitorder='little').astype(bool); print('filas Q6',m.sum(),m.mean())
off=((cab+np.concatenate([[0],np.cumsum(np.where(m,2940,2016))[:-1]]))|m).astype('u4')
D={'mix':mix,'q5':np.resize(mix[cab:],V*2464).copy(),'q6':np.resize(mix[cab:],V*2940).copy()}
class T(C.Structure): _fields_=[('d',C.c_void_p),('off',C.c_void_p),('bits',C.c_int),('n',C.c_int),('V',C.c_int),('x',C.c_void_p),('xi',C.c_void_p),('sx',C.c_void_p),('bs',C.c_void_p),('out',C.c_void_p),('sig',C.c_int)]
L=C.CDLL(A+'/nucleo_mio.dylib'); x=np.random.default_rng(3).normal(size=(16,N)).astype('f'); y=np.zeros((16,V),'f'); xi=np.zeros((16,N),'i1'); sx=np.zeros((16,14),'f'); bs=np.zeros((16,14,16),'i4')
def corre(k,modo,n):
    t=T(D[k].ctypes.data,off.ctypes.data if k=='mix' else None,{'mix':0,'q5':5,'q6':6}[k],n,V,x.ctypes.data,xi.ctypes.data,sx.ctypes.data,bs.ctypes.data,y.ctypes.data,0)
    a=time.perf_counter()
    if modo=='i8': L.redondea(C.c_void_p(x.ctypes.data),n,C.c_void_p(xi.ctypes.data),C.c_void_p(sx.ctypes.data),C.c_void_p(bs.ctypes.data))
    f=getattr(L,modo); h=threading.Thread(target=f,args=(C.byref(t),)); h.start(); f(C.byref(t)); h.join(); return 1e3*(time.perf_counter()-a)
F=['mix','q5','q6']; t0=time.time(); f=open('cpu.jsonl','a')
for mo,n,R in(('f32',1,30),('i8',1,60),('i8',16,20),('f32',16,9)):
    [corre(k,mo,n) for k in F]; Q={k:[] for k in F}
    for r in range(R):
        o=F[r%3:]+F[:r%3]; o=o[::-1] if r//3%2 else o
        for k in o: Q[k].append(corre(k,mo,n))
    a,b,c=[np.array(Q[k]) for k in F]; g=np.random.default_rng(1); ci=lambda r:np.percentile([np.median(g.choice(r,len(r))) for _ in range(2000)],[2.5,97.5]).round(3)
    print(mo,n,'mediana',*[round(float(np.median(v)),1) for v in(a,b,c)],'mix/q5 %.3f'%np.median(a/b),ci(a/b),'mix/q6 %.3f'%np.median(a/c),ci(a/c),'carga',os.getloadavg()[0],flush=True); f.write(json.dumps(dict(modo=mo,n=n,**Q,carga=os.getloadavg()[0]))+'\n')
print(time.time()-t0)
