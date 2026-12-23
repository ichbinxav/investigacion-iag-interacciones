"""A real data example with a fixed, explicit score based on centered pixel covariances.
Uses exact integer sums and the saved split from Interacciones II. Python >= 3.10.
"""
from pathlib import Path
import numpy as np, csv, json, os, math, sys, time
root=Path(__file__).parent
out=root/'resultados';out.mkdir(exist_ok=True)
def matrix(X):
    n=len(X)
    u=X.sum(0)
    # Pixel intensities are integers between 0 and 16. The largest product before
    # squaring is bounded by 256*n*n, within int64 even after squaring here.
    assert (256*n*n)**2<2**63 and X.dtype==np.int64 and X.min()>=0 and X.max()<=16
    q=(n*(X.T@X)-np.outer(u,u))**2
    assert sum(map(int,q.flat))<2**63
    return q
def prepare():
    from sklearn.datasets import load_digits
    from sklearn.model_selection import train_test_split
    X,y=load_digits(return_X_y=True)
    b=np.load(root/'datos/indices_digitos.npz')
    tr,te=b['entrenar'],b['prueba']
    start,test=train_test_split(np.arange(len(y)),test_size=360,stratify=y,random_state=21)
    a,c=train_test_split(start,test_size=216,stratify=y[start],random_state=22)
    assert np.array_equal(a,tr) and np.array_equal(test,te) and np.array_equal(c,b['calibrar'])
    assert np.array_equal(X,X.astype('i8'))
    for tag,idx in [('train',tr),('test',te),('cal',c)]:
        q=matrix(X[idx].astype('i8'))
        np.savetxt(root/'datos'/('cov_'+tag+'.csv'),q,fmt='%d',delimiter=',')
def recover(M):
    n=len(M)
    def score(removed):
        a=[i for i in range(n) if i not in removed]
        return int(M[np.ix_(a,a)].sum())
    total=score(set())
    vals=[total-score({i}) for i in range(n)]
    m=np.zeros((n,n),'i8')
    for i in range(n):
        for j in range(i):
            v=vals[i]+vals[j]-total+score({i,j})
            assert v>=0 and v%2==0
            m[i,j]=m[j,i]=v//2
    for i in range(n):m[i,i]=vals[i]-2*int(m[i].sum())
    assert np.array_equal(m,M)
    return total,np.asarray(vals),m
def solve(M,k,frac=20):
    n=len(M);to_drop=n-k;total,L,m=recover(M)
    P=m.copy();np.fill_diagonal(P,0)
    # Branch on the largest initial deletion loss. Each node represents every
    # completion of the masks determined by previous decisions.
    order=np.argsort(-L,kind='stable')
    L=L[order];P=P[np.ix_(order,order)]
    order=order.tolist()
    # cache optimistic discounts, limited by the exact size of the remaining drop set
    ranks={}
    mandatory=set(order);possible=set();witness=None
    stat=dict(nodes=0,passed=0,failed=0,leaves=0,valid=0,invalid=0)
    terminal=[]
    def visit(r,h,cost,g,deleted):
        nonlocal witness
        stat['nodes']+=1
        left=n-r
        size=math.comb(left,h)
        if size==1:stat['leaves']+=1
        if stat['nodes']>2000000:raise RuntimeError('review search before continuing')
        if h==0:lo=hi=cost
        elif h==left:lo=hi=cost+int(g.sum())-int(P[r:,r:].sum())
        elif cost*frac>total:lo=hi=cost  # Only the lower bound is used in this branch.
        else:
            if (r,h) not in ranks:
                ranks[r,h]=np.sort(P[r:,r:],axis=1)[:,left-h+1:].sum(1)
            lo=cost+int(np.partition(g-ranks[r,h],h-1)[:h].sum())
            hi=cost+int(np.partition(g,left-h)[-h:].sum())
        if lo*frac>total:
            stat['failed']+=1;stat['invalid']+=size
            terminal.append([r,h,deleted,0,lo,size])
        elif hi*frac<=total:
            stat['passed']+=1;stat['valid']+=size
            terminal.append([r,h,deleted,1,hi,size])
            keep=[i for i in order[:r] if (deleted>>i)&1==0]
            mandatory.intersection_update(keep if h else keep+order[r:])
            possible.update(keep if h==left else keep+order[r:])
            if witness is None:witness=sorted(keep+order[r:r+left-h])
        else:
            assert 0<h<left
            visit(r+1,h,cost,g[1:],deleted)
            visit(r+1,h-1,cost+int(g[0]),g[1:]-2*P[r,r+1:],deleted|(1<<order[r]))
    visit(0,to_drop,0,L,0)
    assert stat['valid']+stat['invalid']==math.comb(n,k)
    def one(a):return [i+1 for i in sorted(a)] if a is not None else None
    with open(out/f'certificado_{k}.csv','w',encoding='utf-8',newline='') as f:
        q=csv.writer(f);q.writerow(['decididas','faltan_por_quitar','mascara_retiradas','admite','cota_perdida','cantidad']);q.writerows(terminal)
    return dict(n=n,k=k,total=math.comb(n,k),denominator=total,**stat,order=[i+1 for i in order],core=one(mandatory) if witness is not None else None,example=one(witness),possible=one(possible))
def score(M,S):
    ids=np.array(S)-1
    v=int(M[np.ix_(ids,ids)].sum());t=int(M.sum())
    return dict(numerator=v,denominator=t,ratio=v/t)
def main():
    if '--prepare' in sys.argv:prepare()
    M=np.loadtxt(root/'datos/cov_train.csv',delimiter=',',dtype='i8')
    T,L,B=recover(M)
    result={'unbudgeted':[int(i)+1 for i,c in enumerate(L) if int(c)*20>T],'tau':'19/20'}
    print('Global',result,flush=True)
    for k in [40,41,42]:
        t=time.time();s=solve(M,k)
        if s['example'] is not None:
            s['scores']={tag:score(np.loadtxt(root/f'datos/cov_{tag}.csv',delimiter=',',dtype='i8'),s['example']) for tag in ['train','test','cal']}
        result[str(k)]=s
        print(k,round(time.time()-t,2),{j:s[j] for j in ['valid','nodes','leaves','core','example']},s.get('scores',{}),flush=True)
        (out/'digitos.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
