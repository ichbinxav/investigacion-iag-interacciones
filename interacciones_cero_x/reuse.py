"""Diagnóstico optimista con orden y márgenes de referencia almacenados."""
from init import *
D=W.astype('d')
radius=np.max(np.linalg.norm(D,axis=1))+1e-8
def reusable(old,new,margin):
    return margin>2*radius*np.linalg.norm(old.astype('d')-new)+1e-6
counts=dict(transitions=0,skips=0,perturbed=0,skips_perturbed=0)
for name in ['fresh','audit']:
    for seq in np.load(iv/(name+'.npy')):
        for j in range(16):x=red.step(seq[j],j)
        for j in range(8):
            v=D@x.astype('d')
            ids=np.argsort(-v,kind='stable')[:4]
            if j:
                counts['transitions']+=1
                if reusable(old,x,margin):
                    counts['skips']+=1
                    assert np.array_equal(prev,ids[:3])
            prev=ids[:3];old=x.copy()
            margin=min(-np.diff(v[ids]))
            near=x.copy();near[0]=np.nextafter(near[0],np.float32(np.inf))
            counts['perturbed']+=1
            if reusable(x,near,margin):
                counts['skips_perturbed']+=1
                assert np.array_equal(prev,np.argsort(-(D@near.astype('d')),kind='stable')[:3])
            x=red.step(int(ids[0]),16+j)
print(counts);(base/'reuse.json').write_text(json.dumps(counts,indent=2))
