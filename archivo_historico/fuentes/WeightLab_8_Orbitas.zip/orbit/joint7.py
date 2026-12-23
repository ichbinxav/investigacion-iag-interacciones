"""Layerwise calibration on the quantized trajectory. No parameters added to the decoder."""
from model import *
from pathlib import Path
import resource,hashlib
from pack import unframe,unpack
def rowpos(sh,b):
 start=0
 if b.startswith(b'P'):
    _,r=unframe(b[1:]);_,r=unframe(r);start=len(b)-len(r)
 if b[start:start+1]!=b'E':return None
 assert struct.unpack_from('<I',b,start+1)[0]==0
 return start+5+2*sh[1]

class Patched(Model):
 def __init__(self,num,tag,patch=None):
    super().__init__(num,tag);self.patch={} if patch is None else patch
 def stream(self,key):
    for i,sh,o,n in self.idx[key]:
        self.file.seek(o);b=self.file.read(n)
        if o in self.patch:
            t,d=self.patch[o]
            assert 0<=t and t+len(d)<=n
            b=b[:t]+d+b[t+len(d):]
        yield i,unpack(sh,b)
 def get(self,k,ix=0):
    i,sh,o,n=self.idx[k][ix];self.file.seek(o);b=self.file.read(n)
    t=rowpos(sh,b) if len(sh)==2 else 1
    if t is None:return None,None
    if len(sh)==1:assert b[:1]==b'F'
    return (o,t),np.frombuffer(b,dtype='<f2',count=sh[0],offset=t).astype('d')
 def put(self,pos,v):
    o,t=pos;self.patch[o]=(t,v.astype('<f2').tobytes())
 def save(self,name):
    with open(name+'.patch','wb') as f:
        for o,(t,d) in sorted(self.patch.items()):f.write(struct.pack('<III',o,t,len(d))+d)
 def apply(self,name):
    with open(name+'.patch','rb') as f:
        while h:=f.read(12):
            o,t,n=struct.unpack('<III',h);b=f.read(n);assert len(b)==n
            self.patch[o]=(t,b)
    return self
def digest(m,path=None):
    h=hashlib.sha256();f=m.file;f.seek(0)
    out=open(path,'xb') if path else None
    def add(b):
        h.update(b)
        if out:out.write(b)
    def copy(n):
        while n:
            b=f.read(min(n,1<<20));assert b;n-=len(b);add(b)
    for o,(t,d) in sorted(m.patch.items()):
        assert f.tell()<=o+t
        copy(o+t-f.tell());f.seek(len(d),1);add(d)
    copy(m.bytes-f.tell())
    if out:assert out.tell()==m.bytes;out.close()
    return h.hexdigest()
def mean(x):return x.mean((0,1),dtype=np.float64)
def dot(x,y):return mean(x*y)
def fp(x):return x.astype('<f2').astype('d')
def adjust(m,l,x,target,method):
    k=f'gpt_neox.layers.{l}.';att=k+'attention.dense';mlp=k+'mlp.dense_4h_to_h'
    p,a=m.get(att+'.weight');q,b=m.get(mlp+'.weight');r,c=m.get(mlp+'.bias')
    A,B=m.branches
    E=target-x
    ea,eb,ec=mean(A),mean(B),mean(E)
    aa=dot(A,A)-ea**2;bb=dot(B,B)-eb**2;ab=dot(A,B)-ea*eb
    ae=dot(A,E)-ea*ec;be=dot(B,E)-eb*ec;ee=dot(E,E)
    reg=.25
    P=aa*(1+reg)+1.e-10;Q=bb*(1+reg)+1.e-10
    if method.startswith('bias'):da=db=np.zeros_like(a)
    elif method=='diag':da=ae/P;db=be/Q
    elif method=='tied':da=db=(ae+be)/(P+Q+2*ab)
    else:
        det=P*Q-ab**2
        da=(ae*Q-be*ab)/det;db=(be*P-ae*ab)/det
    assert (a>0).all() and (b>0).all()
    # include null option per channel, interpolate joint direction after clipping
    best=ee.copy();u=np.zeros_like(a);v=u.copy();w=u.copy()
    for step in ([.5] if method=='bias' else [.25,.5,.75,1.]):
        du=fp(a*(1+step*da.clip(-.4,.4)))/a-1
        dv=fp(b*(1+step*db.clip(-.4,.4)))/b-1
        dw=fp(c+step*ec-du*ea-dv*eb)-c
        value=ee+P*du**2+Q*dv**2+2*ab*du*dv-2*(ae*du+be*dv)+(dw+du*ea+dv*eb-ec)**2-ec**2
        sel=value<best
        for y,z in zip([best,u,v,w],[value,du,dv,dw]):y[sel]=z[sel]
    new=x+u.astype('f')*A+v.astype('f')*B+w.astype('f')
    err=dot(target-new,target-new)
    sel=(err>ee)
    for y in [u,v,w]:y[sel]=0
    new[:,:,sel]=x[:,:,sel]
    m.put(p,a*(1+u));m.put(q,b*(1+v));m.put(r,c+w)
    m.log.append(dict(layer=l,before=ee.mean(),after=dot(target-new,target-new).mean(),std_u=u.std(),std_v=v.std(),rejected=int(sel.sum())))
    m.uv.extend((u,v))
    return new
def calibrate(num,tag,methods,cal=None):
 C=np.load('cal.npy')[:6 if num==1000 else 12] if cal is None else cal
 gold=[]
 def watch(l,x):
    gold.append(x.copy());return x
 t=Model(num,'fp');t.adjust=watch;t.hidden(C);t.file.close()
 print('teacher',num,len(C),flush=True)
 for method in methods:
    start=time.time()
    m=Patched(num,tag);m.log=[];m.uv=[];m.branches=[]
    def track(x,k,hook):
        y=Model.linear(m,x,k,hook)
        if k.endswith(('attention.dense','mlp.dense_4h_to_h')):m.branches.append(y-m.weight(k+'.bias'))
        return y
    def fit(l,x):
        y=adjust(m,l,x,gold[l],method);m.branches=[]
        return y
    m.linear=track;m.adjust=fit
    m.hidden(C)
    name=f'{num}_{tag}_{method}'
    m.save(name)
    np.save(name+'_uv.npy',m.uv)
    md=digest(m);m.file.close()
    print(name,md,m.log[-1],time.time()-start,flush=True)
    s=Patched(num,tag).apply(name)
    assert digest(s)==md
    result=s.eval(np.load('dev.npy'))
    print(name,'dev',result['ppl'],result['accuracy'],flush=True)
    json.dump(dict(sha256=md,wall=time.time()-start,rssKiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,layers=m.log,dev=result),open(name+'.json','w'))
    s.file.close()
if __name__=='__main__':calibrate(int(sys.argv[1]),sys.argv[2],sys.argv[3:])
