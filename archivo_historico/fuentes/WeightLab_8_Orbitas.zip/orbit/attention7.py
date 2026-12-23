import numpy as np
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
