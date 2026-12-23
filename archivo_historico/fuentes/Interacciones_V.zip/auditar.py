"""Read-only checks of finite certificates, widths, cut traces and the joint house design."""
import csv,json,math,itertools
from pathlib import Path
import numpy as np
p=Path(__file__).parent;R=p/'resultados'
def data(n):return json.loads((R/(n+'.json')).read_text())
def main():
    pairs=list(csv.DictReader((R/'testigos.csv').open()))
    cuts=data('cortes');tot=0;calls=0
    for name,d in cuts.items():
        a=data(name);n=a['n'];threshold=round(a['scale']*10000)//5
        K=a['optimal']['model']['k'];S=a['optimal']['model']['mask']
        N=2**n;tot+=N
        z=np.load(R/(name+'.npz'),allow_pickle=False)
        F=z['full'];w=z['width'];M=z['inputs'];tar=z['target'];test=z['test']
        y=np.loadtxt(p/'datos'/(name+'.csv'),skiprows=1,delimiter=',')[:,-1]
        assert np.array_equal(tar,np.rint(y*10000))
        assert np.array_equal(np.sort(np.r_[test,z['train']]),np.arange(len(tar)))
        masks=np.arange(N);pop=np.array([i.bit_count() for i in range(N)])
        for u in range(N):
            keep=[i for i in range(n) if (u>>i)&1]
            other=[i for i in range(n) if i not in keep]
            B=F.transpose(keep+other).reshape((math.prod(F.shape[i] for i in keep),-1))
            assert w[u]==np.ptp(B,axis=1).max()
        lost,wrong=z['missing1'],z['corrupt1']
        for u in range(N):
            dists=pop[u^masks]
            assert lost[u]==w[masks[(dists<=1)&((u&masks)==masks)]].max()
            assert wrong[u]==w[masks[(dists<=2)&((u&masks)==masks)]].max()
        assert pop[w<=threshold].min()==K and w[S]==w[pop==K].min()
        assert int(abs(2*F-z['reconstruction']).max())==w[S]
        assert np.sum(w==0)==1
        for arr,col in [(F/10000,'full'),(np.broadcast_to(z['reconstruction'],F.shape)/20000,'reduced')]:
            assert abs(a[col]['mae']-abs(arr[tuple(M[test].T)]-y[test]).mean())<1e-10
        extremes={}
        for inp,yy in zip(map(tuple,M),tar):
            l,h=extremes.get(inp,(yy,yy));extremes[inp]=min(l,yy),max(h,yy)
        assert max(h-l for l,h in extremes.values())/20000==a['raw_floor']
        proofs=[r for r in pairs if r['dataset']==name]
        assert sorted(int(b['mask']) for b in proofs)==masks[pop==K-1].tolist()
        for b in proofs:
            x,y=[tuple(map(int,b[k+'_point'].split())) for k in ('low','high')]
            assert F[x]==int(b['low_int']) and F[y]==int(b['high_int']) and F[y]-F[x]>threshold
            assert all(x[i]==y[i] for i in range(n) if (int(b['mask'])>>i)&1)
        eligible=np.ones(N,dtype=bool)
        for e in d['cuts']:
            u=e['mask'];x,y=tuple(e['lo']),tuple(e['hi'])
            delta=sum(1<<j for j in range(n) if x[j]!=y[j])
            assert eligible[u] and (delta&u)==0 and F[y]-F[x]==e['width']>threshold
            assert pop[u]==min(pop[eligible])
            eligible&=(masks&delta)!=0
        assert min(pop[eligible])==d['k']==K and w[d['mask']]<=threshold and eligible[d['mask']]
        calls+=len(d['cuts'])+1
        assert len(d['cuts'])+1==d['calls']
        for e in a['signed']:
            i,j=[a['features'].index(e[f]) for f in ('a','b')]
            vv=np.diff(np.diff(F,axis=j),axis=i)
            assert e['positive']==(vv>0).sum()>0 and e['negative']==(vv<0).sum()>0
    print(len(pairs),'witnesses,',tot,'masks,',calls,'oracle calls OK')
    r=data('habitaciones');D=np.asarray(r['D'])
    samples=np.loadtxt(p/'datos/temperaturas.csv',skiprows=1,delimiter=',',usecols=range(1,9),dtype=int)
    h=samples[:r['train']];y=samples[r['train']:]
    assert np.array_equal(D,(h[:,:,None]-h[:,None,:]).max(0))
    assert (((y[:,:,None]-y[:,None,:])-D).max((1,2))<=0).sum()==r['envelope_ok']
    # Directly enumerate all possible 2-bit encodings, up to complementing columns.
    words=np.array([(0,)+s for s in itertools.product(range(4),repeat=7)])
    popcount=np.array([0,1,1,2])
    dist=popcount[words[:,:,None]^words[:,None,:]]
    width=D[:,None,:]+D.T[:,:,None]
    count=0
    for k in range(1,9):
        for A in itertools.combinations(range(8),k):
            sep=(width[list(A)]<=9000).sum(0)
            if np.diag(sep).min()<3:continue
            assert k>=5
            if k==5:
                count+=1
                assert not np.any((dist+sep>=3).all((1,2)))
            if k>=6:
                assert not np.any((dist[(words<2).all(1)]+sep>=3).all((1,2)))
    assert count==15
    for f in data('conjunto'):
        A=[r['zones'].index(z) for z in f['anchors']]
        hamming=np.array([[sum(j!=k for j,k in zip(b,c)) for c in f['code']] for b in f['code']])
        threshold=int(round(2000*f['bound']))
        assert ((width[A]<=threshold).sum(0)+hamming>=2*f['t']+1).all()
        assert not ((width[A]<threshold).sum(0)+hamming>=2*f['t']+1).all()
    assert data('contraste')['discrepancies']==0
    print('House bound, 15 x 16,384 candidate labels, and joint designs OK')
if __name__=='__main__':main()
