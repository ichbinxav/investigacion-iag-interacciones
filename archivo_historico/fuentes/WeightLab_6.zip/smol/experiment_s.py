"""SmolLM2, 2.5 bpw E8, regularized teacher-input compensation and row-gain search."""
import os
os.environ['OPENBLAS_NUM_THREADS']=os.environ['OMP_NUM_THREADS']='2'
import codec
from codec import *
from model import attention,norm,metrics
from scipy.special import expit
from scipy.linalg import cho_factor,cho_solve
import hashlib
def price(w,pay,plan,center):
    m,d=w.shape
    scale=plan[0] if plan else np.ones(d,'f')
    mu=w.mean(0).astype('<f2').astype('f') if center else np.zeros(d,'f')
    base=(w-mu)*scale
    rms=np.sqrt((base*base).mean(1,keepdims=True)).clip(1.e-7)
    pay=pay-2*(m+d*(1+int(center)))-4
    target=8*pay/w.size
    g=2**(target-2.057)
    sl=slice(None,None,max(1,m//64))
    sample=base[sl]/rms[sl]
    y,sym=points(sample*g,plan)
    def entropy(sy):
        cnt=np.bincount(sy.reshape(-1).astype('i')+32768)
        prob=cnt[cnt>0]/sy.size
        return -(prob*np.log2(prob)).sum()
    g*=2**((target-entropy(sym)-.013)*1.1)
    prefix=struct.pack('<I',int(center))+scale.astype('<f2').tobytes()+(mu.astype('<f2').tobytes() if center else b'')
    for it in range(10):
        row=(rms/g).clip(1.e-7).astype('<f2')
        y,sym=points(base/row.astype('f'),plan)
        raw=rans.encode(sym.reshape(-1,1))
        if len(raw)<=pay:
            assert np.array_equal(sym,rans.decode(raw).reshape(m,d))
            break
        g*=2**((target-8*len(raw)/w.size-.009)*1.12)
    else: raise ValueError('rate infeasible')
    return prefix+row.tobytes()+raw,it
class Comp(Writer):
    def __init__(self,m,tag,alpha):
        super().__init__(m,tag)
        self.alpha=alpha
        total=self.params*5//16
        cap=total-self.file.tell()-180*(len(self.parts)+8)-2*(self.params-self.nm)
        def delta(k):
            if k=='model.embed_tokens.weight':return .60
            if 'self_attn' in k:return .20
            if 'down_proj' in k:return .075
            return 0
        base=(8*cap-sum(delta(k)*int(np.prod(shape)) for k,(_,_,shape) in self.parts.items() if len(shape)==2))/self.nm
        self.rates={k:base+delta(k) for k,(_,_,s) in self.parts.items() if len(s)==2}
        print('override: 2.5 bpw cap, matrix prices',base,base+.6,'target',total,flush=True)
    def qstore(self,k,w,plan=None,center=False):
        key='model.embed_tokens.weight' if k.startswith('emb') else k
        data,j=price(w,int(w.size*self.rates[key]/8),plan,center)
        self.write(k,w.shape,data);self.stat.append([k,len(data),j]);self.seen.add(key)
        return recover(data,w.shape)
    def linearpair(self,scope,keys,x,xc):
        # Only the calibration rows are used for computing the full-precision guide and adjustment.
        plan=factor(xc,damp=.04)
        if self.alpha:
            H=xc.T@xc
            H.flat[::len(H)+1]+=.22*np.mean(np.diag(H))
            R=cho_solve(cho_factor(H,lower=True,check_finite=False),(xc.T@(x-xc)),check_finite=False).T
            del H
        first=[];second=[]
        for key in keys:
            k=scope+key+'.weight'
            w=self.get(k)
            if self.alpha:first.append(x@w.T)
            if self.alpha:
                w+=self.alpha*(w@R)
            wc=self.qstore(k,w,plan)
            second.append(xc@wc.T)
        if not self.alpha:first=[a.copy() for a in second]
        return first,second
    def encode2(self):
        start=time.time()
        cfg=self.cfg;eps=cfg['rms_norm_eps']
        tokens=np.load(self.m+'/cal.npy')[:8]
        x=self.emb(tokens.ravel())
        xc=np.empty_like(x)
        for i in range(0,cfg['vocab_size'],8192):
            wc=self.qstore('emb'+str(i),self.emb(slice(i,i+8192)),center=True)
            sel=(tokens.ravel()>=i)&(tokens.ravel()<i+len(wc))
            xc[sel]=wc[tokens.ravel()[sel]-i]
            del wc
        for i in range(cfg['num_hidden_layers']):
            scope=f'model.layers.{i}.'
            w=self.get(scope+'input_layernorm.weight')
            a,b=self.linearpair(scope+'self_attn.',['q_proj','k_proj','v_proj'],norm(x,w,eps),norm(xc,w,eps))
            b=attention(*b,cfg,*tokens.shape)
            a=attention(*a,cfg,*tokens.shape) if self.alpha else b
            a,b=self.linearpair(scope+'self_attn.',['o_proj'],a,b)
            x+=a[0];xc+=b[0]
            w=self.get(scope+'post_attention_layernorm.weight')
            a,b=self.linearpair(scope+'mlp.',['gate_proj','up_proj'],norm(x,w,eps),norm(xc,w,eps))
            for z in [a,b]:
                z[0]*=expit(z[0]);z[0]*=z[1];del z[1]
            a,b=self.linearpair(scope+'mlp.',['down_proj'],a[0],b[0])
            x+=a[0];xc+=b[0]
            del a,b
            print('layer',i+1,round(time.time()-start,2),sum(t[-1] for t in self.stat),round(float(np.mean((x-xc)**2)**.5),4) if self.alpha else None,self.file.tell(),flush=True)
        self.get('model.norm.weight')
        assert set(self.parts)==self.seen
        length=self.file.tell()
        self.file.close()
        assert length*16<=self.params*5
        with open(self.m+'/'+self.tag+'.e8','rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
        log=dict(params=self.params,bytes=length,bpw=8*length/self.params,elapsed=time.time()-start,sha256=h,alpha=self.alpha)
        print(log,flush=True)
        json.dump(dict(**log,matrices=self.stat),open(self.m+'/'+self.tag+'_counts.json','w'))
def test(tag):
    src=Reader('s',tag)
    tok=np.load('s/test.npy')
    t=time.time()
    h=np.vstack([forward(src,b) for b in np.array_split(tok,2)])
    log=metrics(src,tok,h)
    log.update(seconds=time.time()-t,model='s',tag=tag,split='test',params=src.params)
    print({k:v for k,v in log.items() if k!='samples'},flush=True)
    json.dump(log,open('s/'+tag+'_test.json','w'),indent=2)
if __name__=='__main__':
    tag=sys.argv[1]
    if 'make' in sys.argv: Comp('s',tag,float(sys.argv[2])).encode2()
    if 'test' in sys.argv:test(tag)
