"""Frozen-state output-only ablation and exact NLL decomposition in float64 sums."""
from fast import *
from scipy.special import logsumexp
def run(num,tag):
 t=np.load('ud9.npy')
 m=version(num,'base');c=version(num,tag)
 assert not m.patch and not c.patch and m.rows is None
 head=m.get('model.norm.weight')
 p=OUT/f'{num}_base_ud.npz'
 with np.load(p) as ck:
    assert str(ck['sha'])==size(m)['sha256'] and int(ck['i'])==m.cfg['num_hidden_layers']
    if 'input_sha' in ck:assert str(ck['input_sha'])==hashlib.sha256(t.tobytes()).hexdigest()
    a=ck['x']
 y=norm(a,head,m.cfg['rms_norm_eps']).reshape(*t.shape,-1)[:,:-1].reshape(-1,len(head))
 labels=t[:,1:].ravel()
 mass=np.full(len(y),-np.inf)
 logt=np.full(len(y),np.nan)
 before=np.full(len(y),-np.inf);after=before.copy()
 change=np.zeros(len(y))
 for i in range(0,m.cfg['vocab_size'],2048):
    w=m.emb(slice(i,i+2048))
    r=y@w.T
    idx=np.flatnonzero((labels>=i)&(labels<i+len(w)))
    logt[idx]=r[idx,labels[idx]-i]
    j=c.rows[(c.rows>=i)&(c.rows<i+len(w))].astype('i')-i
    if len(j):
        r0=r[:,j].astype('d')
        r1=(y@c.extra[np.searchsorted(c.rows,j+i)].T).astype('d')
        before=np.logaddexp(before,logsumexp(r0,axis=1))
        after=np.logaddexp(after,logsumexp(r1,axis=1))
        sel=idx[np.isin(labels[idx]-i,j)]
        jj=np.searchsorted(j,labels[sel]-i)
        change[sel]=r1[sel,jj]-r0[sel,jj]
        r[:,j]=-np.inf
    top=r.max(1)
    r-=top[:,None];np.exp(r,out=r)
    mass=np.logaddexp(mass,top+np.log(r.sum(1,dtype='d')))
    del r
 z0=np.logaddexp(mass,before);z1=np.logaddexp(mass,after)
 nll=z0-logt;gap=z1-z0-change
 assert np.isfinite(nll).all()
 base=json.loads(Path(num+'_base_ud.json').read_text())['ud']
 both=json.loads(Path(num+'_'+tag+'_ud.json').read_text())['ud']
 assert abs(np.log(base['ppl'])-nll.mean())<1.e-5
 h=np.isin(labels,c.rows)
 out=dict(control=float(base['ppl']),head_only=float(np.exp((nll+gap).mean())),tied=both['ppl'],targets=int(h.sum()),total=len(h),logZ=float((z1-z0).mean()),minus_delta_true_logit=float(-change.mean()),delta_head=float(gap.mean()),delta_both=float(np.log(both['ppl']/base['ppl'])),head_pct=float(100*np.expm1(gap.mean())),samples=gap.reshape(len(t),-1).mean(1).tolist())
 out['additional_input_effect']=out['delta_both']-out['delta_head']
 print({k:v for k,v in out.items() if k!='samples'},flush=True)
 Path(num+'_head9.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':run(*sys.argv[1:])
