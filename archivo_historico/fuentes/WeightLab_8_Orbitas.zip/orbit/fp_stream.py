"""Layerwise FP reference, to avoid keeping all 2.09 GB resident. Public F16 weights."""
from model import *
from pathlib import Path
import tempfile,subprocess,resource,hashlib
class Stream:
 def __init__(self):
    self.url='https://huggingface.co/EleutherAI/pythia-1b/resolve/main/model.safetensors'
    h=Path('larger/head1').read_bytes();off=len(h);groups={}
    for k,i in json.loads(h[8:]).items():
        if i.get('dtype')!='F16':continue
        s=k.split('.')[2] if k.startswith('gpt_neox.layers.') else k.rsplit('.',1)[0]
        groups.setdefault(s,[]).extend([x+off for x in i['data_offsets']])
    self.ranges=[(min(v),max(v)) for v in groups.values()]
    self.a=self.b=0;self.fp=None;self.hashes={}
 def seek(self,o):
    if not self.a<=o<self.b:
        if self.fp:self.fp.close()
        self.a,self.b=next((a,b) for a,b in self.ranges if a<=o<b)
        self.fp=tempfile.TemporaryFile()
        for attempt in range(3):
            self.fp.seek(0);self.fp.truncate()
            r=subprocess.run(['curl','-fsSL','--max-time','170','--range',str(self.a)+'-'+str(self.b-1),self.url],stdout=self.fp)
            if r.returncode==0 and self.fp.tell()==self.b-self.a:break
        else:raise ValueError((self.a,self.b))
        self.fp.seek(0);digest=hashlib.file_digest(self.fp,'sha256').hexdigest()
        self.hashes[str(self.a)+'-'+str(self.b)]=digest
        print(self.a,self.b,digest,flush=True)
    self.fp.seek(o-self.a)
 def read(self,n):return self.fp.read(n)
if __name__=='__main__':
    import model
    model.open=lambda *args:Path('larger/head1').open('rb')
    m=Model(1000,'fp');del model.open
    assert m.total==1011781632
    m.file.close();m.file=Stream()
    if len(sys.argv)>1:
        folder=Path(sys.argv[1]);mark=folder/'fp_resume.npz'
        if mark.exists():
            with np.load(mark) as data:
                m.resume=data['x'];m.start_layer=int(data['l'])+1;m.file.hashes=json.loads(str(data['sha']))
        def checkpoint(l,x):
            tmp=folder/'fp_in_progress.npz'
            np.savez(tmp,l=l,x=x,sha=json.dumps(m.file.hashes));tmp.replace(mark)
            return x
        m.adjust=checkpoint
    r=m.eval(np.load('new8.npy')[::4])
    r.update(maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,ranges=m.file.hashes)
    assert len(m.file.hashes)==19
    print(r['ppl'],r['accuracy'],r['seconds'],flush=True)
    json.dump(r,open('1000_fp_new8.json','w'))
