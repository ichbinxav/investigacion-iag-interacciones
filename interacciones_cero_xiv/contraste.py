from init import *
from motor import Index
import importlib.util
sp=importlib.util.spec_from_file_location('prev',base.parent/'interacciones_cero_xiii/motor.py')
prev=importlib.util.module_from_spec(sp);sp.loader.exec_module(prev)
idx=[prev.Index(W,u),Index(W,u)]
results=[]
for name in ['fresh','audit']:
    s=np.zeros((2,4),'i8');visits=[]
    for seq in np.load(iv/(name+'.npy')):
        for i,j in enumerate(seq[80:96]):x=red.step(j,i)
        ref=idx[0].ask(x,True)
        y=[p.ask(x) for p in idx]
        for k,r in enumerate(y):
            assert np.array_equal(ref[:3],r[:3])
            s[k]+=r[[4,5,6,7]]
        visits.append(int(y[0][4]-y[1][4]))
    results.append(dict(split=name,counts=s.tolist(),wins=sum(i>0 for i in visits),losses=sum(i<0 for i in visits),ties=visits.count(0)))
print(results);(base/'contraste.json').write_text(json.dumps(results,indent=2))
