"""Resumable F16 forward. Preserve every completed layer. Four windows at a time."""
from fp_stream import *
import model
model.open=lambda *args:Path('larger/head1').open('rb')
m=Model(1000,'fp');del model.open
m.file.close();m.file=Stream();ids=np.load('new8.npy')[::4]
folder=Path(sys.argv[1]);mark=folder/'fp_resume.npz'
start=time.time()
if mark.exists():
 with np.load(mark) as d:X=d['x'];k=int(d['l'])+1;m.file.hashes=json.loads(str(d['sha']))
else:k=0;X=None
print('completed',k,flush=True)
m.norm=lambda x,key: x if key.endswith('final_layer_norm') else Model.norm(m,x,key)
for l in range(k,16):
    out=[]
    m.start_layer=l;m.layers=l+1
    for i in range(0,len(ids),4):
        if X is not None:m.resume=X[i:i+4]
        out.append(m.hidden(ids[i:i+4]).reshape(4,128,2048))
    X=np.concatenate(out);del out
    m.resume=X
    tmp=folder/'fp_in_progress.npz'
    np.savez(tmp,l=l,x=X,sha=json.dumps(m.file.hashes));tmp.replace(mark)
    print('layer',l,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
del m.norm
m.resume=X;m.start_layer=16;m.layers=16
r=m.eval(ids)
r.update(maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,ranges=m.file.hashes,final_stage_s=time.time()-start)
assert len(m.file.hashes)==19
print(r['ppl'],r['accuracy'],r['seconds'],flush=True)
json.dump(r,open('1000_fp_new8.json','w'))
