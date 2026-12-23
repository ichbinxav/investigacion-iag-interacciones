from pack import *
from e8 import matrix,factor
from pathlib import Path
import hashlib
def build1(tags):
 src=Model(1000,'fp');t=time.perf_counter();print(src.total,flush=True)
 cfg=json.load(open('config1.json'))
 assert cfg['num_attention_heads']==src.heads and cfg['hidden_size']==src.dim and cfg['num_hidden_layers']==src.layers and cfg['rotary_pct']==.25
 caps={'mix':2.5,'ref':4}
 # reference and low rate both protect output projection, same E8 family
 outs={tag:Writer(1000,tag) for tag in tags}
 nv=50304*2048
 vector=sum(sh[0] for k,arr in src.idx.items() for i,sh,o,n in arr if len(sh)==1)
 body=src.total-2*nv-vector
 rates={'mix':(1.82,2.0),'ref':(3.96,3.96)}
 budgets={tag:int(caps[tag]*src.total/8) for tag in tags}
 br={tag:(8*(budgets[tag]-vector*2-25000)-sum(rates[tag])*nv)/body for tag in tags}
 print(br,flush=True)
 def hook(k,w,x):
    plan=factor(x,.04) if x.shape[1]<=2048 else None
    if plan is None:
        rms=np.sqrt((x*x).mean(0)).clip(1e-6)
        scale=np.clip((rms/np.median(rms))**.45,.3,4).astype('<f2')
    for tag,o in outs.items():
        b,_=matrix(w if plan else w*scale.astype('f'),plan,int(br[tag]*w.size/8))
        if plan is None:b=b[:4]+scale.tobytes()+b[4+2*len(scale):]
        o.add(k,0,w.shape,b'E'+b)
    if '4h_to_h' in k:print('body',k,time.perf_counter()-t,flush=True)
    return w
 x=src.hidden(np.load('cal.npy'),hook)
 u=eigh(x.T@x,subset_by_index=[2047,2047])[1].T.copy()
 for k,arr in src.idx.items():
    if len(arr[0][1])==1:
        for i,w in src.stream(k):
            for o in outs.values():o.add(k,i,w.shape,b'F'+w.astype('<f2').tobytes())
 # block schedule by empirical stats, no permutation in reference
 freq=np.load('freq.npy')+1.5*(18000/(np.arange(50304)+2000))**1.25
 order=np.argsort(-freq,kind='stable')
 if 'mix' in outs:outs['mix'].add('_order',0,[0],z(order.astype('<u2').tobytes()))
 for end,k in enumerate(['gpt_neox.embed_in.weight','embed_out.weight']):
    mat=np.memmap(src.path,offset=src.idx[k][0][2],dtype='<f2',mode='r',shape=(50304,2048))
    mu=mat.mean(0,dtype=np.float32) if end else 0
    score=np.array([.32*np.log2(np.mean(freq[order[i:i+1024]])) for i in range(0,len(order),1024)])
    score-=np.average(score,weights=[min(1024,50304-i) for i in range(0,50304,1024)])
    for tag,o in outs.items():
        for j,i in enumerate(range(0,len(order),1024)):
            ids=order[i:i+1024] if tag=='mix' else slice(i,i+1024)
            w=mat[ids].astype('f')-mu
            rate=rates[tag][end]+(score[j] if tag=='mix' else 0)
            prefix=b''
            if end:
                a=w@u.T;w-=a@u;prefix=b'P'+frame(u.tobytes())+frame(a.tobytes())
            b,_=matrix(w,None,int(w.size*rate/8)-1-len(prefix))
            o.add(k,i,w.shape,prefix+b'E'+b)
        print(k,tag,time.perf_counter()-t,flush=True)
 for tag,o in outs.items():
    o.finish();assert o.n==src.total and os.stat(o.name).st_size<=budgets[tag]
    with open(o.name,'rb') as f:print(o.name,hashlib.file_digest(f,'sha256').hexdigest())
def test(tag):
 m=Model(1000,tag)
 ids=np.load('hold.npy')[::4]
 r=m.eval(ids);m.file.close()
 json.dump(r,open('billion_'+tag+'.json','w'))
 print(tag,{k:v for k,v in r.items() if k!='loss'},flush=True)
if __name__=='__main__':
 if 'build' in sys.argv:build1(['mix','ref'])
 for tag in sys.argv[1:]:
    if tag!='build':test(tag)
