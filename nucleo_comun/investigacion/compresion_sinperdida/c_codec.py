from st import *;import ctypes as C,time,sys
L=C.CDLL('./codec.so');P=C.c_void_p;i64=C.c_int64
L.enc.restype=L.encf.restype=i64;L.enc.argtypes=[P,i64,i64,C.c_int,P,P];L.dec.argtypes=[P,i64,i64,C.c_int,P];L.encf.argtypes=[P,i64,P];L.decf.argtypes=[P,i64,P];L.clases.argtypes=[P,i64,i64,P]
f=ST(GPTQ);a=lambda x:x.ctypes.data;buf=np.zeros(300_000_000,np.uint8);res={}
for K in (1,16):
    N=B=0;te=td=0;ok=True
    for l in range(24):
        for m in MODS:
            w=np.array(f.raw(f'model.layers.{l}.{m}.qweight'));I,O=w.shape[0]*8,w.shape[1];cl=np.zeros((I//128,O),np.uint8);o=np.empty_like(w);o[:]=1
            t=time.perf_counter()
            if K>1:L.clases(a(w),I,O,a(cl))
            n=L.enc(a(w),I,O,K,a(cl),a(buf));t1=time.perf_counter();L.dec(a(buf),I,O,K,a(o));t2=time.perf_counter()
            te+=t1-t;td+=t2-t1;ok&=np.array_equal(w,o);N+=I*O;B+=n
    res[f'indices_K{K}']=dict(pesos=N,bytes=B,bits=8*B/N,ns_cod=te/N*1e9,ns_dec=td/N*1e9,exacto=bool(ok));print(K,res[f'indices_K{K}'],flush=True);json.dump(res,open('c_codec.json','w'),indent=1)
e=np.array(f.raw('model.embed_tokens.weight')).ravel();t=time.perf_counter();n=L.encf(a(e),e.size,a(buf));t1=time.perf_counter();o=np.ones_like(e);t2=time.perf_counter();L.decf(a(buf),e.size,a(o));t3=time.perf_counter()
res['vocabulario']=dict(valores=e.size,bytes=n,bits=8*n/e.size,ns_cod=(t1-t)/e.size*1e9,ns_dec=(t3-t2)/e.size*1e9,exacto=bool(np.array_equal(e,o)));print(res['vocabulario'])
json.dump(res,open('c_codec.json','w'),indent=1)
