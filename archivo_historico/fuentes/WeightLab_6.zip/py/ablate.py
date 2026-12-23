from select6 import *
from scipy.optimize import milp
def main():
 label='1.24';a=np.load('menus/'+label+'.npz');N=a['N'];Z=a['Z'];H=a['H'];G,M=N.shape
 info=json.load(open('c124_bound.json'));cap=info['cap']
 freqscore=np.array([smooth[order[i:i+len(w)]].sum() for i,w in grid(W)])[:,None]
 sizes=np.array([w.size for _,w in grid(W)])[:,None]
 rate=N*8/sizes
 scores={'prior':freqscore*2**(-2*rate),'weights':np.zeros_like(rate),'tangent':(Z-H).mean(2)}
 for g,(i,w) in enumerate(grid(W)):
    for j in range(M):
        ww=unpack(w.shape,Path(f'bank/{i}-{j}').read_bytes())
        scores['weights'][g,j]=np.sum((ww-w)**2)
 choices={'c124':np.array(info['choices'])}
 for tag,sc in scores.items():
    c=sc-sc.min(1,keepdims=True);c=c/np.mean(c)*1000
    res=milp(c.ravel(),integrality=1,bounds=Bounds(0,1),constraints=[LinearConstraint(kron(eye(G),np.ones((1,M))),1,1),LinearConstraint(N.ravel(),ub=cap)],options={'time_limit':10,'mip_rel_gap':1e-8})
    j=res.x.reshape(G,M).argmax(1);assert N[np.arange(G),j].sum()<=cap
    choices[tag]=j
    wr=Writer(70,tag);m=Model(70,'c124')
    wr.add('_order',0,[0],z(order.astype('<u2').tobytes()))
    for k,arr in m.idx.items():
        if k=='embed_out.weight':continue
        for i,sh,off,n in arr:m.file.seek(off);wr.add(k,i,sh,m.file.read(n))
    for (i,w),jj in zip(grid(W),j):wr.add('embed_out.weight',i,w.shape,Path(f'bank/{i}-{jj}').read_bytes())
    wr.finish()
    assert path(tag).stat().st_size*8<=2.5*src.total
 ids=np.load('hold.npy');m=Model(70,'c124')
 x=np.concatenate([m.hidden(b) for b in np.array_split(ids,3)])
 y=m.mapping[ids[:,1:].ravel()]
 out={}
 for name,j in choices.items():
    kl=np.mean(np.log(Z[np.arange(G),j].sum(0))-H[np.arange(G),j].sum(0))
    den=np.full(len(y),-np.inf);truth=np.zeros(len(y))
    for i,w in Model(70,name).stream('embed_out.weight'):
        logits=x@w.T;den=np.logaddexp(den,logsumexp(logits,1))
        ix=np.where((y>=i)&(y<i+len(w)))[0];truth[ix]=logits[ix,y[ix]-i]
    d=(den-truth).reshape(-1,128).mean(1)
    out[name]=dict(cal_kl=kl,bytes=path(name).stat().st_size,choices=j.tolist(),loss=d.tolist(),ppl=np.exp(d.mean()))
    print(name,kl,np.exp(d.mean()),flush=True)
 json.dump(out,open('ablate.json','w'))
if __name__=='__main__':main()
