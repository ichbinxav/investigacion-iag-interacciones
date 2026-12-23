"""Inferencia incremental de WL7 safe. La misma caché se usa para todos los métodos."""
import numpy as np
from scipy.special import softmax,erf
class Red:
    def __init__(self,m,limit=256,entrada=None):
        assert not hasattr(m,'mapping') and m.layers==6 and m.dim==512
        self.m=m
        self.emb=entrada if entrada is not None else np.vstack([w for _,w in m.stream('gpt_neox.embed_in.weight')])
        self.weights={k:m.weight(k) for k in m.idx if 'embed' not in k}
        m.weight=self.weights.__getitem__
        self.cache=np.empty((6,2,8,limit,64),'f')
        a=np.arange(limit)[:,None]*10000**(-np.arange(8)/8)
        a=np.tile(a,(1,2)).astype('f')
        self.cs,self.sn=np.cos(a),np.sin(a)
    def step(self,token,t):
        x=self.emb[token]
        def rot(v):
            a=v[:,:16].copy()
            v[:,:16]=a*self.cs[t]+np.concatenate((-a[:,8:],a[:,:8]),1)*self.sn[t]
            return v
        def linear(v,key):
            return self.weights[key+'.weight']@v+self.weights[key+'.bias']
        for l in range(6):
            k=f'gpt_neox.layers.{l}.'
            q,h,v=linear(self.m.norm(x,k+'input_layernorm'),k+'attention.query_key_value').reshape(8,3,64).transpose(1,0,2)
            K,V=self.cache[l]
            K[:,t]=rot(h);V[:,t]=v
            scores=(K[:,:t+1]@rot(q)[:,:,None])[:,:,0]/np.float32(8.)
            out=(softmax(scores,axis=1)[:,None,:]@V[:,:t+1]).reshape(512)
            z=linear(self.m.norm(x,k+'post_attention_layernorm'),k+'mlp.dense_h_to_4h')
            x=x+linear(out,k+'attention.dense')+linear(.5*z*(1+erf(z/np.float32(2**.5))),k+'mlp.dense_4h_to_h')
        return self.m.norm(x,'gpt_neox.final_layer_norm')
