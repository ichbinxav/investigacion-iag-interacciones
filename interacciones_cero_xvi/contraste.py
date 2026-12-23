from init import *
from motor import Index
import importlib.util
sp=importlib.util.spec_from_file_location('prev',base.parent/'interacciones_cero_xiv/motor.py')
prev=importlib.util.module_from_spec(sp);sp.loader.exec_module(prev)
u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4)
idx=[prev.Index(W,u),Index(W,u)]
results=[]
for name in ['fresh','audit']:
    s=np.zeros((2,4),'i8');visits=[];cells=[]
    for seq in np.load(iv/(name+'.npy')):
        for i,j in enumerate(seq[96:112]):x=red.step(j,i)
        ref=idx[0].ask(x,True)
        y=[p.ask(x) for p in idx]
        for k,r in enumerate(y):
            assert np.array_equal(ref[:3],r[:3])
            s[k]+=r[[4,5,6,7]]
        cells.append(int(y[1][9]))
        visits.append(int(y[0][4]-y[1][4]))
    results.append(dict(split=name,counts=s.tolist(),wins=sum(i>0 for i in visits),losses=sum(i<0 for i in visits),ties=visits.count(0),cells=cells))
print(results);(base/'contraste.json').write_text(json.dumps(results,indent=2))
