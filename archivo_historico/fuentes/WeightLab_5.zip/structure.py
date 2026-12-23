from model import Model
import numpy as np,json
def spectra(a):
 s=np.linalg.svd(a,compute_uv=False)
 p=s**2/(s@s)
 return dict(eff=float(np.exp(-(p*np.log(p+1e-30)).sum())),renyi2=float(-np.log2(p@p)),top8=float(p[:8].sum()))
def scan(weights):
 x=np.stack(weights).astype('d')
 rng=np.random.default_rng(42)
 def tt(a):
    # split (i_high,j_high) from (i_low,j_low)
    return spectra(a.reshape(16,16,16,16).transpose(0,2,1,3).reshape(256,256))
 def score(w):
    # leave-one-layer-out, global or within paired regions
    g=(w.sum(0)-w)/(len(w)-1)
    r=w[np.arange(len(w))^1]
    vals=[]
    for v in [g,r]:
        vals.append(float(((w-v)**2).sum()/(w*w).sum()))
        # Bayesian scalar shared predictor, fit even columns, test odd
        a=w[:,:,::2];b=v[:,:,::2]
        gain=(a*b).sum((1,2))/((b*b).sum((1,2))+np.mean(a*a))
        a=w[:,:,1::2];b=v[:,:,1::2]
        vals.append(float(((a-b*gain[:,None,None])**2).sum()/(a*a).sum()))
    return vals
 a=x[0]
 null=np.stack([rng.permutation(t.ravel()).reshape(t.shape) for t in x])
 # Haar energy captured by coarse 2x2 average
 def haar(t):return float((t.reshape(len(t),128,2,128,2).sum((2,4))**2).sum()/4/(t*t).sum())
 return dict(layer=score(x),shuffled=score(null),haar=[haar(x),haar(null)],schmidt=tt(a),shuffle=tt(null[0]),svd=spectra(a),svd_null=spectra(null[0]))
r={}
m=Model(70,'fp')
r['pythia']=scan([m.weight('gpt_neox.layers.%s.attention.query_key_value.weight'%j).reshape(8,3,64,512)[:,0].reshape(512,512)[:256,:256] for j in range(6)])
import struct,pathlib
for tag in ['s','q']:
 path=pathlib.Path(tag+'/model.safetensors')
 with path.open('rb') as f:
    n=int.from_bytes(f.read(8),'little');h=json.loads(f.read(n))
 def read(j):
    a=h[f'model.layers.{j}.self_attn.q_proj.weight']
    t=np.memmap(path,dtype='<u2',offset=n+8+a['data_offsets'][0],shape=tuple(a['shape']),mode='r')
    return (t[:256,:256].astype('u4')<<16).view('f')
 r[tag]=scan([read(i) for i in range(6)])
json.dump(r,open('structure.json','w'),indent=2)
