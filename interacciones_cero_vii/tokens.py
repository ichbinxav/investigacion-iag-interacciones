from ranking import solve,minimum
from pathlib import Path
import numpy as np,sys,os,time,json
base=Path.cwd();iv=base.parent/'interacciones_cero_iv'
sys.path[:0]=[str(Path(sys.argv[1]).resolve()),str(iv)]
os.chdir(sys.argv[1])
from model import Model
from modelo import Red
m=Model(70,'safe');red=Red(m)
W=np.vstack([w for _,w in m.stream('embed_out.weight')])
t=time.perf_counter()
H=W.astype('f2').astype('f')
e=np.linalg.norm(W.astype('d')-H,axis=1)
res=dict(setup=time.perf_counter()-t,rows=len(W),steps=0,opened=0,minimum=0,optimal=0,full_s=0,partial_s=0,hist=[0]*4)
D=W.astype('d')
for seq in np.load(iv/'fresh.npy'):
    for j in range(16):x=red.step(seq[j],j)
    for j in range(8):
        t=time.perf_counter()
        z=H@x
        gap=e*np.linalg.norm(x.astype('d'))+0.002
        ids,c,ext=solve(z-gap,z+gap,lambda i:W[i].astype('d')@x,3)
        res['partial_s']+=time.perf_counter()-t
        t=time.perf_counter()
        truth=D@x.astype('d')
        expected=np.argsort(-truth,kind='stable')[:3]
        res["full_s"]+=time.perf_counter()-t
        b=sum((uval,-i)>(truth[ids[-1]],-ids[-1]) for i,uval in enumerate(z+gap) if i not in ids)+minimum(z-gap,z+gap,truth,ids,ext)
        assert 0<=c-b<=3
        assert np.all(abs(truth-z)<=gap) and np.array_equal(ids,expected)
        res['steps']+=1;res['opened']+=c;res['minimum']+=b;res['optimal']+=int(c==b);res['hist'][c-b]+=1
        x=red.step(ids[0],16+j)
print(res);(base/'tokens.json').write_text(json.dumps(res,indent=2,default=int))
