"""Independent audit of path supports, prediction certificates and experimental tables.
Run on the unmodified study package with Python and NumPy, assertions enabled.
"""
from pathlib import Path
from collections import Counter
import csv, json
from statistics import median
import numpy as np
p=Path(__file__).parent;R=p/'resultados'
def rows(f):return list(csv.DictReader(open(R/(f+'.csv'),encoding='utf-8')))
def load(f):return json.loads((R/(f+'.json')).read_text())
def trytree(tree,x,S):
    j=0;mask=0
    while tree[j][0]>=0:
        i,t,l,r,_=tree[j]
        if not (S>>i&1):return j,mask
        mask|=1<<i
        j=l if int(x[i])<=t else r
    return j,mask
def possible(tree):
    a=[set() for _ in tree]
    for j in range(len(tree)-1,-1,-1):
        i,b,l,r,c=tree[j]
        a[j]={c} if i<0 else a[l]|a[r]
    return a
def vote(v):
    cnt=Counter(v)
    return max(range(10),key=lambda c:cnt[c])
def run():
    data=np.load(p/'datos/digitos.npz');x,y=data['X'],data['y']
    ids=np.load(p/'datos/indices_digitos.npz');te=ids['prueba'];ca=ids['calibrar']
    forest=load('bosque');possiblelabels=[possible(tree) for tree in forest];N=(1<<64)-1
    total=0
    pred={};reads={}
    for tag,I in [('cal',ca),('test',te)]:
        expected=np.load(R/('caminos_'+tag+'.npz'))
        assert np.array_equal(I,expected['ids'])
        expected=dict(expected)
        masks=Counter()
        for i,k in enumerate(I):
            v=[];u=0
            for j,tree in enumerate(forest):
                leaf,T=trytree(tree,x[k],N)
                assert T==int(expected['path'][i,j]) and tree[leaf][4]==int(expected['vote'][i,j])
                masks[T]+=1;v.append(tree[leaf][4]);u|=T
            pred[int(k)]=vote(v);reads[int(k)]=u
        inferred={int(r['mask']):int(r['count']) for r in rows(tag+'_learned')}
        assert masks==inferred
        hist=Counter()
        for m,c in masks.items():hist[m.bit_count()]+=c
        curve=[sum(cnt for i,cnt in hist.items() if i>d) for d in range(65)]
        cert=load('intervalos')[tag]
        assert curve==cert['tail']
        for result in rows(tag+'_bands'):
            d=int(result['d']);assert int(result['lower'])<=curve[d]<=int(result['upper'])
        assert sum(hist.values())==101*len(I) and 20*curve[10]>sum(hist.values())>=20*curve[11]
        total+=len(masks)
    rr=rows('votos')
    assert len(rr)==360*8
    for v in rr:
        i=int(v['idx']);s=int(v['mask']);w=pred[i]
        assert w==int(v['prediction']) and s.bit_count()==int(v['reads']) and int(v['y'])==y[i]
        if v['method']=='full':assert s==reads[i]
        if v['method']=='reachable':
            # Inspect only the pixels in the recorded mask. Any possible continuation
            # after an unobserved split lies in the class set of that subtree.
            L=Counter();U=Counter()
            for tree,desc in zip(forest,possiblelabels):
                node,_=trytree(tree,x[i],s);a=desc[node]
                if len(a)==1:L.update(a)
                U.update(a)
            assert L[w]==int(v['lower']) and sum(L.values())==int(v['resolved'])
            assert all(L[w]>U[c] or (L[w]==U[c] and w<c) for c in range(10) if c!=w)
            assert max(U[c] for c in range(10) if c!=w)==int(v['largest_upper'])
    assert sum(pred[int(i)]==y[i] for i in te)==351
    for tag in ['full','maxcov','kl41']:
        z=np.load(R/('red_'+tag+'.npz'))
        q=(x[te][:,z['mask']].astype('f')-8)/8
        for j in range(3):
            q=q@z['w'+str(j)]+z['b'+str(j)]
            if j<2:q=np.maximum(q,0)
        observed=[int(r['prediction']) for r in rows('predicciones') if r['method']==tag]
        assert np.array_equal(observed,q.argmax(1))
    print('Verified',total,'distinct supports across two samples,',len(rr),'forest outputs, 360 exact masks and three neural network variants.')
if __name__=='__main__':run()
