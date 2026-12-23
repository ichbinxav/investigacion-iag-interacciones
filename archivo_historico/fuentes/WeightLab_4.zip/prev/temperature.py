from model import *
def logits(mode):
 m=Model(70,mode)
 head=np.memmap('tmp.head',mode='w+',dtype='f',shape=(50304,512))
 for i,w in m.stream('embed_out.weight'):head[i:i+len(w)]=w
 def data(name):
    ids=np.load(name+'.npy');x=np.vstack([m.hidden(b) for b in np.array_split(ids,len(ids)//4)]);y=ids[:,1:].ravel()
    if hasattr(m,'mapping'):y=m.mapping[y]
    for j in range(0,len(y),32):
        r=x[j:j+32]@head.T
        yield r-r[np.arange(len(r)),y[j:j+32],None]
 # One Newton update at beta=1. Clip and transmit as float32
 grad=curv=0.
 for z in data('dev'):
    p=softmax(z,axis=1);u=(z*p).sum(1)
    grad+=float(u.sum());curv+=float(((z*z*p).sum(1)-u*u).sum())
 del z,p,u
 beta=np.float32(np.clip(1-grad/curv,.85,1.15))
 beta.tofile(f'70_{mode}.beta')
 info=dict(beta=float(beta),bytes=m.bytes+4,bpw=(m.bytes+4)*8/m.total)
 for name in ['test','extra']:
    info[name]=np.array([float(logsumexp(beta*z,axis=1).mean()) for z in data(name)]).reshape(-1,4).mean(1).tolist()
 info['ppl']=float(np.exp(np.mean(info['test']+info['extra'])))
 print(mode,beta,info['ppl'],flush=True)
 json.dump(info,open(f'70_{mode}_temp.json','w'))
for mode in ['v4c','safe']:logits(mode)
