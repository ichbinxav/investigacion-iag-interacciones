from joint7 import *
def obtain(n,tag,method):
 if tag=='fp':return Model(n,tag)
 m=Patched(n,tag)
 if method!='base':m.apply(f'{n}_{tag}_{method}')
 return m
def score(n,tag,method,split):
 m=obtain(n,tag,method);ids=np.load(split+'.npy')
 if n==1000 and split!='dev':ids=ids[::4]
 start=time.time();rr=[]
 for batch in np.array_split(ids,3 if len(ids)>20 else (2 if n==1000 and len(ids)>8 else 1)):rr.append(m.eval(batch))
 r=rr[0].copy();r['loss']=sum([a['loss'] for a in rr],[]);r['ppl']=np.exp(np.mean(r['loss']));r['count']=sum(a['count'] for a in rr);r['accuracy']=sum(a['accuracy']*a['count'] for a in rr)/r['count']
 r.update(seconds=time.time()-start,rssKiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 if not m.raw:r['sha256']=digest(m)
 if n==70 and split=='fresh7':
    ext=np.load('ext7.npy')
    x=np.vstack([m.hidden(b).reshape(len(b),32,-1)[:,-1].copy() for b in np.array_split(ext,4)])
    y=ext[:,-1];y=m.mapping[y] if hasattr(m,'mapping') else y
    den=np.full(len(y),-np.inf);pred=np.zeros_like(y);mx=den.copy();truth=pred.astype('d')
    for i,w in m.stream('embed_out.weight'):
        logits=x@w.T;den=np.logaddexp(den,logsumexp(logits,1))
        ix=np.where((y>=i)&(y<i+len(w)))[0];truth[ix]=logits[ix,y[ix]-i]
        pred=np.where(logits.max(1)>mx,logits.argmax(1)+i,pred);mx=np.maximum(mx,logits.max(1))
    r.update(ext=(den-truth).tolist(),ext_acc=float((pred==y).mean()),ext_hits=(pred==y).tolist())
 print(n,tag,method,split,r['ppl'],r['accuracy'],r.get('ext_acc'),r['seconds'],flush=True)
 json.dump(r,open(f'{n}_{tag}_{method}_{split}.json','w'))
 m.file.close()
if __name__=='__main__':
 for s in sys.argv[3:]:score(int(sys.argv[1]),*s.split(':'),sys.argv[2])
