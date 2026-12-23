import os
os.environ['OPENBLAS_NUM_THREADS']=os.getenv('BLAS9','1')
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
import json,struct,os,sys,time
from pathlib import Path
from scipy.special import expit
def bf(u):
    return (u.astype('u4')<<16).view('f')
class Source:
    def __init__(self,m):
        self.m=m
        self.cfg=json.load(open(m+'/config.json'))
        self.parts={}
        self.params=0
        for path in sorted(Path(m).glob('model*.safetensors')):
            with path.open('rb') as f:
                n=struct.unpack('<Q',f.read(8))[0]
                header=json.loads(f.read(n))
            for k,v in header.items():
                if k=='__metadata__':continue
                assert v['dtype']=='BF16'
                self.parts[k]=path,n+8+v['data_offsets'][0],tuple(v['shape'])
                self.params+=int(np.prod(v['shape']))
        assert self.cfg['tie_word_embeddings'] and len(self.parts)>100
    def raw(self,k):
        p,o,s=self.parts[k]
        return np.memmap(p,offset=o,shape=s,dtype='<u2',mode='r')
    def emb(self,rows):
        return bf(self.raw('model.embed_tokens.weight')[rows])
    def get(self,name):
        return bf(self.raw(name))
    def linear(self,scope,keys,x):
        outs=[]
        for k in keys:
            name=scope+k
            y=x@self.get(name+'.weight').T
            if name+'.bias' in self.parts:y+=self.get(name+'.bias')
            outs.append(y)
        return outs

def norm(x,w,eps):
    return (x*(1/np.sqrt((x*x).mean(-1,keepdims=True)+eps)))*w
def attention(q,k,v,config,n,L):
    h=config['num_attention_heads'];g=config['num_key_value_heads'];d=q.shape[-1]//h
    freq=config['rope_theta']**(-np.arange(0,d,2,dtype='f')/d)
    arg=np.arange(L,dtype='f')[:,None]*freq
    c=np.cos(arg)[:,None,:];s=np.sin(arg)[:,None,:]
    def rotate(x):
        a,b=np.split(x.reshape(n,L,-1,d),2,axis=-1)
        return np.concatenate([a*c-b*s,b*c+a*s],-1).transpose(0,2,1,3)
    q=rotate(q); k=rotate(k);v=v.reshape(n,L,g,d).transpose(0,2,1,3)
    mask=np.triu(np.full((L,L),-np.inf,dtype='f'),k=1)
    result=[]
    for i in range(0,n,2):
        ks=np.repeat(k[i:i+2],h//g,axis=1)
        vs=np.repeat(v[i:i+2],h//g,axis=1)
        a=q[i:i+2]@ks.swapaxes(-1,-2)
        a*=float(d**-.5);a+=mask
        a-=a.max(-1,keepdims=True)
        np.exp(a,out=a);a/=a.sum(-1,keepdims=True)
        result.append((a@vs).transpose(0,2,1,3).reshape(-1,h*d))
    return np.vstack(result)
def forward(src,tokens):
    t=time.time()
    cfg=src.cfg
    eps=cfg['rms_norm_eps']
    x=src.emb(tokens.flatten())
    for i in range(cfg['num_hidden_layers']):
        s=f'model.layers.{i}.'
        w=norm(x,src.get(s+'input_layernorm.weight'),eps)
        a=attention(*src.linear(s+'self_attn.',['q_proj','k_proj','v_proj'],w),cfg,*tokens.shape)
        x+=src.linear(s+'self_attn.',['o_proj'],a)[0]
        w=norm(x,src.get(s+'post_attention_layernorm.weight'),eps)
        gate,up=src.linear(s+'mlp.',['gate_proj','up_proj'],w)
        gate*=expit(gate)
        gate*=up
        del up
        x+=src.linear(s+'mlp.',['down_proj'],gate)[0]
        del gate
        if i%6==5:print('layer',i+1,round(time.time()-t,1),round(float(x.std()),3),flush=True)
    return norm(x,src.get('model.norm.weight'),eps)
def metrics(src,tok,hidden):
    N,L=tok.shape
    x=hidden.reshape(N,L,-1)[:,:-1].reshape(N*(L-1),-1)
    labels=tok[:,1:].ravel()
    target=np.empty(len(x),'f')
    mx=np.full(len(x),-np.inf,'f');z=np.zeros(len(x),'d')
    pred=np.zeros(len(x),'i')
    for s in range(0,src.cfg['vocab_size'],2048):
        w=src.emb(slice(s,s+2048))
        logits=x@w.T
        idx=np.where((labels>=s)&(labels<s+len(w)))[0]
        target[idx]=logits[idx,labels[idx]-s]
        arg=logits.argmax(1)
        cur=logits[np.arange(len(x)),arg]
        pred=np.where(cur>mx,s+arg,pred)
        nm=np.maximum(mx,cur)
        logits-=nm[:,None];np.exp(logits,out=logits)
        z=z*np.exp(mx-nm)+logits.sum(1)
        mx=nm
        del logits
    loss=(mx-target)+np.log(z)
    hits=pred==labels
    return dict(ppl=float(np.exp(loss.mean())),acc=float(hits.mean()),n=len(labels),
        samples=np.stack((loss,hits),axis=-1).reshape(N,L-1,2).mean(1).tolist())
def evaluate(src,tag,part):
    tokens=np.load(src.m+'/'+part+'.npy')
    t=time.time()
    h=np.vstack([forward(src,u) for u in np.array_split(tokens,8 if src.m=='q' else 2)])
    np.save(src.m+'/'+tag+'_'+part+'_hidden.npy',h)
    r=metrics(src,tokens,h)
    r.update(seconds=time.time()-t,model=src.m,tag=tag,split=part,params=src.params)
    print({k:v for k,v in r.items() if k!='samples'},flush=True)
    json.dump(r,open(src.m+'/'+tag+'_'+part+'.json','w'),indent=2)
if __name__=='__main__':
    for m in sys.argv[1:]:
        src=Source(m);print(m,src.params,flush=True)
        evaluate(src,'bf16','test')
