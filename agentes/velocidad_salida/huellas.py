"""SHA-256 de los bytes en RAM y comprobacion de la referencia con una suma sin BLAS (numpy avisa de falsos desbordamientos en matmul)."""
import os,sys,json,hashlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from comun import *; sys.path.insert(1,S28); import archivo2 as A
S={k:compartida(k) for k in('q5','q6','ref')}; tam={**NM,'ref':2*3*16*V*4}; h={k:hashlib.sha256(s.buf[:tam[k]]).hexdigest() for k,s in S.items()}; h['mix']=hashlib.sha256(open(MIX,'rb').read()).hexdigest()
ref=np.ndarray((2,3,16,V),'f4',S['ref'].buf); x=estados().astype('f8'); L=A.Lector(MIX); q6=np.ndarray((V,B6),'u1',S['q6'].buf); e=0
for a in range(0,V,9973):
    b=min(V,a+64)
    for j,w in((0,L.filas(a,b)),(2,A.saca6(np.array(q6[a:b])))): e=max(e,float(np.abs((x[:,None]*w.astype('f8')[None]).sum(2)-ref[0,j,:,a:b]).max()))
print(json.dumps(dict(sha256=h,referencia_finita=bool(np.isfinite(ref).all()),error_max_referencia_sin_BLAS=e)),flush=True); os._exit(0)
