"""Prueba de cuatro bits y ablación de vocabulario con el cuerpo fijado."""
from fast import *
class Four(Backbone):
 def emb(self,rows):
    if isinstance(rows,slice):
        a=rows.start; start=a//8192*8192
        if start not in self.cache:self.cache={start:self.get('emb'+str(start))}
        return self.cache[start][a-start:rows.stop-start]
    out=np.empty((len(rows),self.cfg['hidden_size']),'f')
    for s in np.unique(rows//8192*8192):
        j=rows//8192*8192==s;out[j]=self.get('emb'+str(s))[rows[j]-s]
    return out
def ref():
    m=Four('r');m.cache={}
    t=np.load('ud9.npy')
    x=m.emb(t.ravel())
    for i in range(24):
        layer(m,i,x,t.shape[1],len(x))
        if i%4==3:print('ref',i+1,flush=True)
    hh=norm(x,m.get('model.norm.weight'),m.cfg['rms_norm_eps'])
    r=metrics(m,t,hh)
    print('ref',r['ppl'],r['acc'])
    Path('s_ref_ud.json').write_text(json.dumps(dict(ud=r,bytes=m.size,bpw=8*m.size/m.params)))
def ablate(num,candidate,without,split):
    # For unaffected inputs, hidden states are exactly the same.
    m=version(num,without);model=version(num,candidate)
    assert m.patch==model.patch and m.rows is None and model.rows is not None
    other=f'{num}_{candidate}_{split}'
    t=np.load('ud9.npy' if split=='ud' else 'test7.npy' if num=='b' else 'test.npy')
    L=t.shape[1]
    with np.load(OUT/(other+'.npz')) as file:
        assert str(file['input_sha'])==hashlib.sha256(t.tobytes()).hexdigest() and int(file['i'])==m.cfg['num_hidden_layers'] and str(file['sha'])==size(model)['sha256']
        x=file['x'].reshape(len(t),L,-1)
    ids=np.flatnonzero(np.isin(t,model.rows).any(1))
    if len(ids):
        a=m.emb(t[ids].ravel())
        for i in range(m.cfg['num_hidden_layers']):layer(m,i,a,L,len(a))
        x[ids]=a.reshape(len(ids),L,-1)
    hh=norm(x.reshape(len(t)*L,-1),m.get('model.norm.weight'),m.cfg['rms_norm_eps'])
    r=metrics(m,t,hh)
    print(num,candidate,without,split,len(ids),r['ppl'],r['acc'])
    data=size(m);data[split]=r;data['recalculated']=ids.tolist()
    Path(f'{num}_{without}_{split}.json').write_text(json.dumps(data))
if __name__=='__main__':
    if sys.argv[1]=='ref':ref()
    else:ablate(*sys.argv[1:])
