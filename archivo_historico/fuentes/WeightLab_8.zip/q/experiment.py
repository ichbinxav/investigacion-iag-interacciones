from codec import *
from model import metrics
class Mix(Writer):
 def linear(self,scope,keys,x):
    plan=factor(x,.035) if x.shape[1]<=2048 else None
    for key in keys:
        k=scope+key+'.weight';w=self.get(k)
        if plan is None:
            # use channel scaling, even for wide down projections
            imp=np.sqrt(np.mean(x*x,axis=0)).clip(1e-6)
            scale=np.clip((imp/np.median(imp))**.45,.3,4).astype('f2')
            b,j=matrix(w*scale.astype('f'),None,int(w.size*self.body/8))
            self.write(k,w.shape,b[:4]+scale.tobytes()+b[4+2*len(scale):])
            self.stat.append([k,len(b),j])
        else:
            self.bpw=self.body
            self.store(k,w,plan)
        self.seen.add(k)
    return Source.linear(self,scope,keys,x)
 def run(self):
    t=time.time()
    V=self.cfg['vocab_size'];d=self.cfg['hidden_size'];v=V*d
    self.body=(self.bpw*self.nm-1.72*v)/(self.nm-v)
    print('body',self.body,flush=True)
    h=forward(self,np.load(self.m+'/cal.npy')[:8])
    assert set(self.parts)-self.seen=={'model.embed_tokens.weight'}
    # first 4 directions of final activations, protect the tied table 
    u=np.linalg.eigh(h.T@h)[1][:,-4:].T.copy().astype('<f2')
    fixed=2*(u.size+V*4)+64
    room=int(self.params*2.5/8)-self.file.tell()-180*(1+V//2048)-fixed
    rate=8*room/v;print('vocab',rate,flush=True)
    self.file.write(b'') 
    offsets=np.arange(0,V,2048)
    sizes=np.minimum(2048,V-offsets)
    raw=np.maximum(.0,1.3-.47*np.log2(1+offsets/4096.))
    base=rate-raw@sizes/V
    for i,b in zip(offsets,raw):
        a=self.emb(slice(i,i+2048));c=(a@u.astype('f').T).astype('<f2')
        w=a-c.astype('f')@u.astype('f')
        data,j=matrix(w,None,int(w.size*(base+b)/8),True)
        data=(u.tobytes() if not i else b'')+c.tobytes()+data
        self.write('emb'+str(i),w.shape,data)
        self.stat.append(['emb'+str(i),len(data),j])
    length=self.file.tell();self.file.close()
    assert length*8<=2.5*self.params
    info=dict(params=self.params,bytes=length,bpw=8*length/self.params,elapsed=time.time()-t)
    print(info,flush=True)
    json.dump(dict(**info,matrices=self.stat),open(self.m+'/mix_counts.json','w'))
class MixRead(Reader):
 def __init__(self,m,tag):
    super().__init__(m,tag)
    self.d=self.cfg['hidden_size']
    self.fp.seek(self.parts['emb0'][0]);self.u=np.frombuffer(self.fp.read(8*self.d),'<f2').astype('f').reshape(4,-1)
 def get(self,k):
    if not k.startswith('emb'):return super().get(k)
    off,n,shape=self.parts[k];self.fp.seek(off);data=self.fp.read(n)
    if k=='emb0':data=data[8*self.d:]
    a=np.frombuffer(data,'<f2',shape[0]*4).astype('f').reshape(-1,4)
    w=recover(data[shape[0]*8:],shape)
    return w+(a-w@self.u.T)@self.u
if __name__=='__main__':
 m=sys.argv[1]
 if 'make' in sys.argv:Mix(m,'mix').run()
 if 'test' in sys.argv:
    s=MixRead(m,'mix');t=time.time()
    ids=np.load(m+'/test.npy')
    h=forward(s,ids)
    r=metrics(s,ids,h);r['seconds']=time.time()-t
    print(r['ppl'],r['acc'],r['seconds'])
    json.dump(r,open(m+'/mix_test.json','w'))
