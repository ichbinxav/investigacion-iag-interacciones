import os,sys,time,json,hashlib,ctypes as ct
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parent
iv=base.parent/'interacciones_cero_iv';iii=base.parent/'interacciones_cero_iii'
sys.path[:0]=[str(Path(sys.argv[1]).resolve()),str(iv),str(iii)]
os.chdir(sys.argv[1])
from model import Model
from modelo import Red
from entrada import Entrada
from empaquetar import pack
from formato import decode
from capas import reducir
a=Model(70,'safe');orig=Red(a)
W=np.vstack([w for _,w in a.stream('embed_out.weight')])
a.stream=lambda k:[(0,orig.emb)]
m=Model(70,'safe');red=Red(m,entrada=Entrada(m));reducir(red)
u,q,meta,_,_=decode(Path(os.environ.get('IC03',iii/'salida.ic03')).read_bytes())
res={}
for f in ['fresh','audit']:
    errors=total=0
    for seq in np.load(iv/(f+'.npy')):
        h=a.hidden(seq[None])
        m.stream=lambda k:((int(i),red.emb[i][None]) for i in np.unique(seq))
        v=m.hidden(seq[None])
        assert h.tobytes()==v.tobytes()
        truth=(h@W.T).argmax(1)
        best=np.full(len(h),-np.inf);idx=np.zeros(len(h),int)
        for i in range(0,len(q),1024):
            t=meta[i:i+1024].astype('f')
            w=q[i:i+1024]*t[:,0:1]+t[:,3:4]*u
            assert np.array_equal(W[i:i+len(w)],w)
            z=v@w.T
            j=z.argmax(1);score=z[np.arange(len(h)),j];mask=score>best
            best[mask]=score[mask];idx[mask]=i+j[mask]
        errors+=int(np.sum(idx!=truth));total+=len(h)
    assert errors==0
    res[f]=dict(posiciones=total,diferencias=errors)
    print(res,flush=True)
(base/'lote.json').write_text(json.dumps(res,indent=2)+'\n')
