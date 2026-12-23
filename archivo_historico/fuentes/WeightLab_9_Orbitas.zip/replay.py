"""Re-use states only if the input rows are unchanged. Always recompute the full softmax."""
from fast import *
def replay(num,choice,which,source='base'):
 m=version(num,choice);base=version(num,source)
 assert base.patch==m.patch and base.rows is None
 t=np.load('ud9.npy' if which=='ud' else 'test7.npy' if num=='b' else 'test.npy')
 n,L=t.shape
 with np.load(OUT/f'{num}_{source}_{which}.npz') as c:
    assert str(c['input_sha'])==hashlib.sha256(t.tobytes()).hexdigest() and str(c['sha'])==size(base)['sha256'] and int(c['i'])==m.cfg['num_hidden_layers']
    x=c['x'].reshape(n,L,-1)
 hit=np.flatnonzero(np.isin(t,m.rows).any(1))
 if len(hit):
    a=m.emb(t[hit].ravel())
    for i in range(m.cfg['num_hidden_layers']):
        layer(m,i,a,L,len(a))
        if i%4==3:print('rerun',i+1,flush=True)
    x[hit]=a.reshape(len(hit),L,-1)
 hh=norm(x.reshape(n*L,-1),m.get('model.norm.weight'),m.cfg['rms_norm_eps'])
 r=metrics(m,t,hh)
 print(num,choice,which,len(hit),r['ppl'],r['acc'])
 data=size(m);data[which]=r;data['recalculated']=hit.tolist()
 Path(f'{num}_{choice}_{which}.json').write_text(json.dumps(data))
if __name__=='__main__':replay(*sys.argv[1:])
