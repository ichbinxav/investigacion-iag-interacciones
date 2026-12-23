from pathlib import Path
import numpy as np,sys,os,time,json
base=Path.cwd();iv=base.parent.parent/'interacciones_cero_iv'
sys.path[:0]=[str(Path(sys.argv[1]).resolve()),str(iv)]
os.chdir(sys.argv[1])
from model import Model
from modelo import Red
m=Model(70,'safe');red=Red(m)
W=np.vstack([w for _,w in m.stream('embed_out.weight')])
sys.path.insert(0,str(base.parent.parent/'interacciones_cero_iii'))
from formato import decode
u,q,mta,sums,h=decode(Path(os.environ.get('IC03',base.parent.parent/'interacciones_cero_iii'/'salida.ic03')).read_bytes())
D=W.astype('d')
u=u.astype('d')/np.linalg.norm(u.astype('d'))
X=[]
for f in ['fresh','audit']:
    for seq in np.load(iv/(f+'.npy')):
        for j in range(16):x=red.step(seq[j],j)
        X.append(x)
X=np.array(X,dtype='d')
CM=D.mean(0)
wc=D-CM
s=wc@u; E=wc-s[:,None]*u
H=X@u;Y=X-H[:,None]*u
c=X@CM
normE=np.linalg.norm(E,axis=1)
assert np.all(normE>0)
direct=X@D.T
top=np.argsort(-direct,axis=1,kind='stable')[:,:3]
seed=np.partition(direct[:,:64],-3,axis=1)[:,-3]
res={}
for bits,scale in [(3,.59),(4,.34)]:
    k=2**(bits-1)
    step=scale*normE/np.sqrt(512)
    q=np.clip(np.floor(E/step[:,None]),-k,k-1).astype('i1')
    Q=(q+.5)*step[:,None]
    F=E-Q
    delta=np.linalg.norm(F,axis=1)
    bound=c[:,None]+H[:,None]*s+Y@Q.T+np.linalg.norm(Y,axis=1)[:,None]*delta+1.e-7
    assert (bound>=direct).all()
    # La simulación cuenta solo los productos completos solicitados.
    # El techo de las filas se ha calculado previamente por lotes.
    used=[]
    for j in range(len(X)):
        ids=np.arange(64)
        values=D[ids]@X[j]
        for start in range(64,len(D),1024):
            cut=np.partition(values,-3)[-3]
            add=np.flatnonzero(bound[j,start:start+1024]>=cut)+start
            ids=np.r_[ids,add]
            values=np.r_[values,D[add]@X[j]]
        assert (ids[np.argsort(-values,kind='stable')[:3]]==top[j]).all()
        used.append(len(ids))
    res[bits]=dict(queries=len(X),pairs=len(X)*len(D),initial_pruned=int((bound[:,64:]<seed[:,None]).sum()),adaptive_pruned=int(len(X)*len(D)-sum(used)),adaptive_min=min(used),adaptive_max=max(used),discrepancies=0)
print(res)
(base/'filtro.json').write_text(json.dumps(res,indent=2))
