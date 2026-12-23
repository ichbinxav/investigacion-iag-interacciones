from model import *
from pathlib import Path
import resource,hashlib
from lexicon import lex
def score(m,ids,M,C):
 H=m.hidden(ids);y=ids[:,1:].ravel();inc=M[ids[:,:-1].ravel()]>0;assert C[y[inc]].all()
 if hasattr(m,'mapping'):y=m.mapping[y];C=C[np.argsort(m.mapping)]
 den=np.full(len(y),-np.inf);part=den.copy();mx=den.copy();pred=np.zeros_like(y);true=np.full_like(mx,np.nan)
 for i,w in m.stream('embed_out.weight'):
    r=H@w.T;den=np.logaddexp(den,logsumexp(r,1));sel=(y>=i)&(y<i+len(w));true[sel]=r[sel,y[sel]-i]
    a=r.max(1);pred=np.where(a>mx,r.argmax(1)+i,pred);mx=np.maximum(mx,a)
    c=C[i:i+len(w)]
    if c.any():part=np.logaddexp(part,logsumexp(r[:,c],1))
 assert np.isfinite(den-true).all()
 def sumrows(v):return v.reshape(len(ids),-1).sum(1).tolist()
 return dict(nll=sumrows(den-true),hits=sumrows(pred==y),num=sumrows(inc),group=sumrows(inc*(den-part)),within=sumrows(inc*(part-true)),right=sumrows(inc*(pred==y)))
def run(folder,n,tag):
 ids=np.load(folder/'ud.npy')
 if n==1000:ids=ids.reshape(8,8,65)[:,:2,:].reshape(-1,65)
 _,M,C=lex();m=Model(n,tag);t=time.time()
 with open(m.path,'rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 if '_tokenizer' in m.idx:
    assert sha==json.load(open(f'{n}_{tag}_size.json'))['sha256']
    assert m.bytes*8<=2.5*m.total
 v=score(m,ids,M,C)
 r=dict(n=n,tag=tag,N=m.total,stored=m.bytes,sha256=sha,seconds=time.time()-t,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        ppl=np.exp(np.mean(v['nll'])/64),acc=np.mean(v['hits'])/64,tokens=len(ids)*64,**v)
 json.dump(r,open(f'{n}_{tag}_transfer.json','w'))
 print(n,tag,r['tokens'],round(r['ppl'],4),r['acc'],sum(v['num']),sum(v['group'])/sum(v['num']),sum(v['within'])/sum(v['num']),r['seconds'],flush=True)
if __name__=='__main__':
 for tag in sys.argv[3:]:run(Path(sys.argv[1]),int(sys.argv[2]),tag)
