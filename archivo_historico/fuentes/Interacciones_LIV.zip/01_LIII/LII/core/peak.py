"""Exploratory add-on. Extra direct 8-bit addressable pixel reads, paid for separately."""
from recycle import *
from scipy.fft import idctn
def peak(pred,upper,probe,threshold=.9):
    # freeze the reconstruction, test maximum against the original digital frame
    rows=len(pred);hit=np.zeros(rows,bool);spent=np.zeros(rows,int)
    for i,(p,b) in enumerate(zip(pred,upper)):
        radius=np.sqrt(N)*b
        if p.max()-radius>=threshold:
            hit[i]=True;continue
        for j in np.argsort(-p):
            if p[j]+radius<threshold:break
            spent[i]+=1
            if probe(i,j)>=threshold:hit[i]=True;break
    return hit,spent
def ask(raw,Q,no):
    x=dctn(raw.reshape(-1,32,32),axes=(1,2),norm='ortho').reshape(-1,N)[:,freq]
    c,u,y=run(lambda sel,l,r:x[sel]@Q[:,l:r]+no[sel,l:r],len(x),.05)
    pred=idctn((y@Q.T)[:,np.argsort(freq)].reshape(-1,32,32),axes=(1,2),norm='ortho').reshape(-1,N)
    hits,count=peak(pred,u,lambda i,j:raw[i,j])
    # Ground truth below, after policy has decided
    truth=(raw.max(1)>=.90);old=pred.max(1)>=.90
    return pd.DataFrame(dict(signed=c,extra=count,total=c+count,positive=truth.astype(int),
            missed=truth&~old,spurious=~truth&old,after_miss=truth&~hits,after_spurious=~truth&hits,
            rmse=np.sqrt(((pred-raw)**2).mean(1))))
def test():
    out=[]
    def add(ds,k,a):
        a['dataset']=ds;a['i']=np.arange(k,k+len(a));out.append(a)
    add('spike',0,ask(np.eye(N),design(np.random.default_rng(952)),np.zeros((N,N))))
    for idx,ds in enumerate(['SVHN','CIFAR','Fashion']):
        bank,rnoise=np.random.default_rng(5202+idx),np.random.default_rng(9500+idx)
        X=load(ds)
        for k in range(1000 if ds=='CIFAR' else 0,len(X),500):
            raw=X[k:k+500].reshape(-1,N)/255.
            add(ds,k,ask(raw,design(bank),rnoise.uniform(-eps,eps,raw.shape)))
        print(ds,flush=True)
    t=pd.concat(out)
    ref=pd.read_csv('recycled.csv.gz').query('method=="recycle" and tol==.05')
    match=t.merge(ref,on=['dataset','i'],validate='one_to_one')
    assert len(match)==45032 and (match.signed==match.cost).all() and np.allclose(match.rmse_x,match.rmse_y)
    t.to_csv('peak.csv.gz',index=False)
    t['above']=t.total>N
    summary=t.groupby('dataset').agg(n=('i','size'),positives=('positive','sum'),miss=('missed','sum'),false=('spurious','sum'),new_miss=('after_miss','sum'),new_false=('after_spurious','sum'),more=('extra','mean'),total=('total','mean'),maximum=('total','max'),over=('above','sum'))
    summary.to_csv('peak_summary.csv');print(summary.to_string())
    print('matched results',len(match),match.missed.sum(),match.spurious.sum(),match.after_miss.sum(),match.after_spurious.sum(),match.extra.sum(),match.total.sum(),1-match.total.mean()/1024,1-(match.total+match.signed).mean()/1024)
if __name__=='__main__':test()
