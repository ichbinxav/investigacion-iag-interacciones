"""One token at a time, KV cache; direct E8 GEMV including projected vocabulary.
The embedding lookup decodes only one block (<=1024 rows). No caching of decoded matrices in direct mode."""
from joint7 import *
import subprocess,ctypes as ct,resource
from scipy.special import softmax
def start():
 global run
 if not Path('direct.so').exists():subprocess.run('g++ -O3 -march=native -std=c++17 -shared -fPIC direct.cc -o direct.so'.split(),check=True)
 run=ct.CDLL('./direct.so').run;run.argtypes=[ct.c_char_p,ct.c_size_t,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int]
def project(b,shape,x):
 if b[0:1]==b'O':
    n=b[1];b=b[2:];d=shape[1]//n;acc=np.zeros(shape[0],'f')
    for j in range(n):
        bb,b=unframe(b);acc+=project(bb,[shape[0],d],x[j*d:(j+1)*d])
    assert not b
    return acc
 if b[0:1]==b'P':
    u,b=unframe(b[1:]);a,b=unframe(b)
    u=np.frombuffer(u,'<f4').reshape(-1,shape[1]);a=np.frombuffer(a,'<f4').reshape(shape[0],-1)
    t=u@x
    return project(b,shape,x-u.T@t)+a@t
 assert b[0:1]==b'E'
 x=np.ascontiguousarray(x,dtype='f');y=np.empty(shape[0],dtype='f')
 assert run(b[1:],len(b)-1,x.ctypes.data,y.ctypes.data,*shape)
 return y
class Engine:
 def __init__(self,m,dense):
    self.m=m;self.dense=dense;self.inverse=np.argsort(m.mapping) if hasattr(m,'mapping') else np.arange(50304)
    self.arr={};self.kv={}
    for k in m.idx:
        if k.startswith('_'):continue
        if len(m.idx[k][0][1])==1:self.arr[k]=m.weight(k)
        elif dense:self.arr[k]=np.vstack([w for _,w in m.stream(k)])
 def block(self,k,ix):
    _,sh,o,n=self.m.idx[k][ix];self.m.file.seek(o);b=self.m.file.read(n)
    if b[:1] in (b'J',b'K'):
        dt='<f2' if b[:1]==b'J' else '<f4'
        a=np.frombuffer(b,dt,sh[0],1).astype('<f4')
        b=b'P'+frame(self.m.axis)+frame(a.tobytes())+b[1+np.dtype(dt).itemsize*sh[0]:]
    return b,sh
 def lookup(self,i):
    k='gpt_neox.embed_in.weight'
    i=self.m.mapping[i] if hasattr(self.m,'mapping') else i
    if self.dense:return self.arr[k][i].copy()
    if k in self.m.repairs:
        idx,v=self.m.repairs[k];loc=np.flatnonzero(idx==i)
        if loc.size:return v[loc[0]].copy()
    b,sh=self.block(k,i//1024)
    return unpack(sh,b)[i%1024].copy()
 def mul(self,k,x):
    if self.dense:return self.arr[k]@x
    y=np.concatenate([project(*self.block(k,j),x) for j in range(len(self.m.idx[k]))])
    if k in self.m.repairs:
        idx,v=self.m.repairs[k];y[idx]=v@x
    return y
 def norm(self,k,x):
    y=x-x.mean()
    return y/np.sqrt((y*y).mean()+np.float32(1e-5))*self.arr[k+'.weight']+self.arr[k+'.bias']
 def linear(self,k,x):return self.mul(k+'.weight',x)+self.arr[k+'.bias']
 def step(self,token):
    x=self.lookup(token);h=self.m.heads;d=self.m.dim//h;half=d//8
    pos=len(self.kv.get(0,[]))
    angle=np.tile(pos*10000**(-np.arange(half)/half),2).astype('f')
    def rotate(q):
        a=q[:,:half*2]
        return np.c_[a*np.cos(angle)+np.c_[-a[:,half:],a[:,:half]]*np.sin(angle),q[:,half*2:]]
    for l in range(self.m.layers):
        k=f'gpt_neox.layers.{l}.'
        q,key,val=self.linear(k+'attention.query_key_value',self.norm(k+'input_layernorm',x)).reshape(h,3,d).transpose(1,0,2)
        self.kv.setdefault(l,[]).append((rotate(key),val.copy()))
        keys,vals=np.stack(self.kv[l],axis=1)
        scores=np.sum(rotate(q)*keys,axis=2)/np.float32(np.sqrt(d))
        out=np.sum(vals*softmax(scores,axis=0)[:,:,None],axis=0).reshape(-1)
        u=self.linear(k+'mlp.dense_h_to_4h',self.norm(k+'post_attention_layernorm',x))
        x=x+self.linear(k+'attention.dense',out)+self.linear(k+'mlp.dense_4h_to_h',.5*u*(1+erf(u/np.float32(2**.5))))
    y=self.mul('embed_out.weight',self.norm('gpt_neox.final_layer_norm',x))
    return y[self.m.mapping] if hasattr(self.m,'mapping') else y
def model():
 return Model(70,sys.argv[2])
def bench(mode):
 start()
 ids=np.load('new8.npy')[0,54:70];m=model()
 t=time.perf_counter();engine=Engine(m,mode=='dense')
 cold=time.perf_counter()-t
 outputs=[];times=[]
 for token in ids:
    t=time.perf_counter();logits=engine.step(token)
    times.append(time.perf_counter()-t);outputs.append(logits)
 rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 np.save('tmp_'+sys.argv[2]+mode+'.npy',np.stack(outputs))
 report=dict(init_s=cold,ms_first=times[0]*1000,median_ms=np.median(times[1:])*1000,steady_positions_s=(len(times)-1)/sum(times[1:]),seconds=times,rss_KiB=rss,top1=np.argmax(outputs,axis=1).tolist(),kv_bytes=len(times)*m.dim*2*m.layers*4)
 print(mode,report)
 json.dump(report,open('speed8_'+sys.argv[2]+mode+'.json','w'))
def verify():
 m=model();ids=np.load('new8.npy')[0,54:71][None,:]
 x=m.hidden(ids)
 truth=np.column_stack([x@w.T for _,w in m.stream('embed_out.weight')])[:,m.mapping]
 results={}
 for kind in ['direct','dense']:
    y=np.load('tmp_'+sys.argv[2]+kind+'.npy')
    err=np.linalg.norm(y-truth,axis=1)/np.linalg.norm(truth,axis=1)
    results[kind]=dict(max_relative=float(err.max()),max_abs=float(abs(y-truth).max()),top1_agreement=int((truth.argmax(1)==y.argmax(1)).sum()))
    assert np.isfinite(y).all() and err.max()<.0001
 print(results);json.dump(results,open('speed8_'+sys.argv[2]+'_check.json','w'))
if __name__=='__main__':
 if sys.argv[1]=='verify':verify()
 else:bench(sys.argv[1])
