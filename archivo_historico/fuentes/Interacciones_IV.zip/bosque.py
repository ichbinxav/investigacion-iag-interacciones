"""Hard-vote digit classifier. Unknown-input simulation uses an accessor that records all physical reads."""
import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[v]='1'
import numpy as np,csv,json
from sklearn.ensemble import RandomForestClassifier
from collections import Counter
from clasificar import load,R,write,p
def train():
    X,y,tr,ca,te=load();X=((X+1)*8).astype('i2')
    m=RandomForestClassifier(n_estimators=101,random_state=20261221,max_features='sqrt',bootstrap=True,n_jobs=1)
    m.fit(X[tr],y[tr])
    model=[]
    for estim in m.estimators_:
        t=estim.tree_
        model.append([[int(f),int(np.floor(v)),int(l),int(r),int(a)] for f,v,l,r,a in zip(t.feature,t.threshold,t.children_left,t.children_right,t.value[:,0,:].argmax(1))])
    (R/'bosque.json').write_text(json.dumps(model,separators=(',',':')))
    np.savez_compressed(p/'datos/digitos.npz',X=X,y=y)
    for name,I in [('cal',ca),('test',te)]:
        obs=[];vals=[];checks=[]
        for tj,tree in enumerate(model):
            vv=[]
            for idx in I:
                mask=0;j=0
                while tree[j][0]>=0:
                    i,b,l,r,_=tree[j]
                    mask|=1<<i
                    j=l if X[idx,i]<=b else r
                obs.append(mask);vv.append(tree[j][4])
            vals+=vv
            assert np.array_equal(vv,m.estimators_[tj].predict(X[I]))
        orig=np.array(obs,'uint64').reshape(len(model),-1).T
        votes=np.array(vals,'int8').reshape(len(model),-1).T
        np.savez_compressed(R/('caminos_'+name+'.npz'),path=orig,vote=votes,ids=I)
        acc=np.mean([np.bincount(v,minlength=10).argmax()==k for v,k in zip(votes,y[I])])
        h=Counter(s.bit_count() for s in obs);d=1
        while sum(s>d for s in map(int.bit_count,obs))/len(obs)>.05:d+=1
        print(name,len(obs),len(set(obs)),sorted(h.items()),'d95',d,'accuracy',acc,flush=True)
if __name__=='__main__':train()
