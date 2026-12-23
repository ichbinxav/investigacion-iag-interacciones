"""Descriptive, paired window (or language) bootstrap. Fixed seed. No multiplicity adjustment."""
from pathlib import Path
import numpy as np, json
def load(path):return json.loads(Path(path+'.json').read_text())
def delta(A,B,group=1):
 a=np.asarray(A['samples']);b=np.asarray(B['samples'])
 assert a.shape==b.shape and A['n']==B['n']
 assert abs(np.exp(a[:,0].mean())/A['ppl']-1)<1e-5
 assert abs(np.exp(b[:,0].mean())/B['ppl']-1)<1e-5
 d=(a-b).reshape(-1,group,2).mean(1)
 rng=np.random.default_rng(20261220)
 means=d[rng.integers(len(d),size=(20000,len(d)))].mean(1)
 q=[.025,.95,.975]
 return dict(n=A['n'],units=len(d),ppl=A['ppl'],reference=B['ppl'],pct=100*np.expm1(d[:,0].mean()),pct_q025_950_975=(100*np.expm1(np.quantile(means[:,0],q))).tolist(),accuracy=A['acc'],dpp=100*d[:,1].mean(),dpp_q025_950_975=(100*np.quantile(means[:,1],q)).tolist(),wins=int((d[:,0]<0).sum()))
def local(name):
 a=load(name+'pooled')
 x=np.array([v['old'] for v in a]);y=np.array([v['check'] for v in a]);g=np.maximum(0,x-y)
 r=.1;h=g-r*x;K=max(1,np.maximum(-h,0).sum()/np.maximum(h,0).sum())
 pos=np.flatnonzero(g>0)
 def oracle(k):
    vals=[]
    for mask in range(2**len(pos)):
        w=np.ones_like(x)
        for i,j in enumerate(pos):
            if mask>>i&1:w[j]=k
        vals.append(w@g/(w@x))
    return max(vals)
 assert abs(oracle(K)-r)<1e-10
 return dict(n=len(x),selected=pos.tolist(),baseSum=x.sum(),candidateSum=y.sum(),saved=g.sum(),median=np.median(y/x),ratio=y.sum()/x.sum(),oracle=g.sum()/x.sum(),oracleEqualRatio=(g/x).mean(),K10=K,envelope={str(k):oracle(k) for k in (1,2,5,10,20)},rates=[v['n'] for v in a],rateBefore=[v['original'] for v in a])
def isfile(k):return Path(k+'.json').exists()
def stats():
 R={}
 for num,base,ref in [('s','mix_test','fb_test'),('b','fit_score','ref_score')]:
    if isfile(num+'pooled'):R[num+'_local']=local(num)
    A=load(base);B=load(ref)
    R[num+'_historical']=delta(A,B)
    for fn in sorted(Path('.').glob(num+'_*_wiki.json')):
        name=fn.stem;z=load(name)
        R[name]=dict(bpw=z['bpw'],size=z['bytes'],vs4=delta(z['wiki'],B),vsbase=delta(z['wiki'],A))
        if isfile(num+'_poolutf_wiki'):R[name]['vsall']=delta(z['wiki'],load(num+'_poolutf_wiki')['wiki'])
    for fn in sorted(Path('.').glob(num+'_*_ud.json')):
        name=fn.stem;z=load(name)
        R[name]=dict(bpw=z['bpw'],size=z['bytes'])
        for r in ['base','ref','pick']:
            if isfile(num+'_'+r+'_ud'):
                control=load(num+'_'+r+'_ud')['ud']
                q=delta(z['ud'],control,2)
                q['lang_pct']=dict(zip(load('ud9').keys(),(100*np.expm1((np.array(z['ud']['samples'])-np.array(control['samples']))[:,0].reshape(-1,2).mean(1))).tolist()))
                R[name]['vs'+r]=q
 if isfile('b_poolutf_extra') and isfile('b_base_extra'):
    R['extra']=delta(load('b_poolutf_extra')['extra'],load('b_base_extra')['extra'])
 for cand in ['pickutf','poolutf']:
    if isfile('b_'+cand+'_wiki'):
        R['direct_'+cand]=delta(load('b_'+cand+'_wiki')['wiki'],load('b_utf_wiki')['wiki'])
 if isfile('b_poolutf_ud'):
    R['direct_ud']=delta(load('b_poolutf_ud')['ud'],load('b_utf_ud')['ud'],2)
 Path('summary.json').write_text(json.dumps(R,indent=2))
 return R
if __name__=='__main__':
 R=stats()
 for k,r in R.items():
    if 'vs4' in r:print(k,r['bpw'],r['vs4']['ppl'],r['vs4']['pct'],r['vsbase']['pct'],r['vs4']['dpp'])
    elif 'vsbase' in r:print(k,r['vsbase']['ppl'],r['vsbase']['pct'],r['vsbase']['wins'])
    else:print(k,str(r)[:240])
