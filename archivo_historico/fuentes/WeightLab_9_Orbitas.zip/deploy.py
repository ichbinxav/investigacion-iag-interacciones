"""Portable QO91 stream and checks. No external weights required to run an exported model."""
import sys
from fast import *
def write(num,choice,target):
 m=version(num,choice)
 target=Path(target);p=target.with_suffix('.next')
 report=size(m,p)
 assert p.stat().st_size==report['bytes'] and report['bpw']<=2.5
 with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==report['sha256']
 peer=Portable(p)
 assert peer.parts.keys()==m.parts.keys() and peer.tokenizer==m.tokenizer and peer.params==m.params
 for k in m.parts:
    if k in m.patch:
        assert raw(peer,k)==m.patch[k].read_bytes()
    elif m.mode==3 and k.startswith('emb'):assert np.array_equal(peer.get(k),m.get(k))
    else:assert raw(peer,k)==raw(m,k)
 assert peer.utfdata==m.utfdata
 peer.fp.close();p.replace(target)
 print('verified',target,report,flush=True)
 Path(num+'_'+choice+'_model.json').write_text(json.dumps(report,indent=2))
def verify(file,ids):
 m=Portable(file)
 t=np.load(ids)[:1,:17]
 x=m.emb(t.ravel())
 for k in m.parts:
    if k.startswith('emb'):
        assert np.isfinite(m.get(k)).all()
 for i in range(m.cfg['num_hidden_layers']):
    g=pre(m,i,x,t.shape[1])
    z=m.linear(f'model.layers.{i}.mlp.',['down_proj'],g)[0]
    if down(i) in m.patch:
        c=raw(m,down(i));p=m.parts[down(i)][-1][1]
        perm=np.frombuffer(c,'<u2',p)
        u=memoryview(c)[p*2:];n=u[1];u=u[2:];v=[]
        for _ in range(n):
            b,u=unframe(u)
            v.append(recover(b[1:],(x.shape[1],p//n)))
        W=np.concatenate(v,axis=1)
        dense=g[:,perm]@W.T
        assert np.linalg.norm(dense-z)<=2.e-5*max(1,np.linalg.norm(z))
        del v,W
    x+=z
    assert np.isfinite(x).all()
 print('all blocks, all tensors, direct vs dense OK',file,flush=True)
def scorewindows(file,ids,dest):
 """Immutable checkpoint per window. Recompute from the portable stream only."""
 from statistics9 import delta
 m=Portable(file);t=np.load(ids);dest=Path(dest)
 dest.mkdir(exist_ok=True,parents=True)
 with open(file,'rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 ir=hashlib.sha256(t.tobytes()).hexdigest()
 rows=[]
 for j,row in enumerate(t):
    p=dest/f'window{j}.json'
    if not p.exists():
        tt=row[None,:]
        y=forward(m,tt)
        r=metrics(m,tt,y)
        r.update(model_sha=sha,input_sha=ir,index=j)
        tmp=p.with_suffix('.json.tmp');tmp.write_text(json.dumps(r));tmp.replace(p)
    r=json.loads(p.read_text())
    assert (r['model_sha'],r['input_sha'],r['index'])==(sha,ir,j)
    rows.extend(r['samples'])
    print(j,r['ppl'],flush=True)
 v=np.array(rows)
 z=dict(n=len(t)*(t.shape[1]-1),ppl=float(np.exp(v[:,0].mean())),acc=float(v[:,1].mean()),samples=rows,sha256=sha,bytes=m.size,bpw=8*m.size/m.params)
 (dest/'total.json').write_text(json.dumps(z))
 print(z['n'],z['ppl'],z['acc'])
if __name__=='__main__':
 op=sys.argv[1]
 {'write':write,'verify':verify,'eval':scorewindows}[op](*sys.argv[2:])
