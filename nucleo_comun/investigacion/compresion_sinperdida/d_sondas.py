# Sondas de dependencia: mezcla de contextos (prequencial), permutacion de control y rango bajo.
from st import *;import ctypes as C,time
L=C.CDLL('./codec.so');L.mezcla.restype=C.c_double;L.mezcla.argtypes=[C.c_void_p,C.c_void_p,C.c_int64,C.c_int64,C.c_int]
f=ST(GPTQ);rng=np.random.default_rng(0);out=open('d_sondas.jsonl','w')
for l,m in ((3,'self_attn.q_proj'),(3,'self_attn.o_proj'),(12,'mlp.up_proj'),(20,'mlp.down_proj'),(20,'self_attn.q_proj')):
    k=f'model.layers.{l}.{m}';q=q_gptq(f,k)
    if q.shape[1]>q.shape[0]: q=q[:,:896]
    else: q=q[:896]
    q=np.ascontiguousarray(q);I,O=q.shape;x=q.astype(np.float32)-8;x2=x*x;X=x2.reshape(I//128,128,O);b=np.ones(I,np.float32)
    for _ in range(3): ag=(X/b.reshape(-1,128,1)).mean(1)+1e-3;b=(x2/np.repeat(ag,128,0)).mean(1)+1e-3
    c=np.repeat(np.round(2*np.log2(ag)).astype(int),128,0)+np.round(2*np.log2(b)).astype(int)[:,None];c=np.clip(c-int(np.median(c))+30,0,63).astype(np.uint8)
    c=np.ascontiguousarray(c);A=lambda q,u:L.mezcla(q.ctypes.data,c.ctypes.data,I,O,u)/q.size
    h=np.bincount(q.ravel(),minlength=16)/q.size;h=h[h>0];r=dict(k=k,forma=[I,O],H0=float(-(h*np.log2(h)).sum()),solo_var=A(q,0),mezcla=A(q,1))
    # control: permutar pesos con igual contexto de varianza destruye toda dependencia salvo la varianza
    qp=q.ravel().copy();cc=c.ravel()
    for v in np.unique(cc): j=np.flatnonzero(cc==v);qp[j]=qp[rng.permutation(j)]
    r['mezcla_permutada']=A(np.ascontiguousarray(qp.reshape(I,O)),1)
    z=x/np.sqrt(np.repeat(ag,128,0)*b[:,None]);s=np.linalg.svd(z,compute_uv=False)**2;s/=s.sum();R=np.cumsum(s)
    r2=np.arange(1,len(s)+1);g=-.5*np.log2(np.maximum(1-R,1e-9))-r2*(I+O)*5/(I*O);j=int(g[:400].argmax())
    r.update(R2_1=float(R[0]),R2_8=float(R[7]),R2_32=float(R[31]),mejor_rango=j+1,ganancia_rango=float(g[j]))
    print(r,flush=True);out.write(json.dumps(r)+'\n');out.flush()
