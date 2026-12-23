from stream import *
from mixed import compress
from tablemix import root
import time
while not Path('state27.npy').is_file():time.sleep(2)
states=np.load('state27.npy')
normjob=jobs(28)[-1];fetch(normjob);normbuf=name(normjob).read_bytes()
w=bf(normbuf);x=[norm(s[CAL:],w) for s in states]
y=np.zeros((4,len(truth)));den=np.full_like(y,-np.inf);mx=den.copy();pred=np.zeros(y.shape,'i4')
start=0;carry=b""
with (root/'head.partial').open('wb') as f,ThreadPoolExecutor(3) as pool:
 ts=jobs(28)[:-1];tasks={}
 for j,t in enumerate(ts):
  for k in range(j,min(j+3,len(ts))):
   if k not in tasks:tasks[k]=pool.submit(fetch,ts[k])
  tasks[j].result();buf=name(t).read_bytes()
  name(t).unlink();buf=carry+buf;cut=len(buf)//(3584*2*16)*(3584*2*16);carry=buf[cut:];buf=buf[:cut];f.write(compress(buf,3584)[0])
  for at in range(0,len(buf),3584*2*1024):
   W=bf(buf[at:at+3584*2*1024]).reshape(-1,3584)
   for i in range(4):
    if i<3:Z=W if i==0 else quant(W,4 if i==1 else 3)
    r=x[i]@Z.T;den[i]=np.logaddexp(den[i],logsumexp(r,1));sel=(truth>=start)&(truth<start+len(W));y[i,sel]=r[sel,truth[sel]-start]
    v=r.max(1);pred[i]=np.where(v>mx[i],r.argmax(1)+start,pred[i]);mx[i]=np.maximum(mx[i],v)
   start+=len(W)
  print(j,start,flush=True)
 f.write(normbuf)
assert start==152064
os.replace(root/'head.partial',root/'head.w')
out={}
for i,k in enumerate(['bf16','fixed4','mix','coupled']):
 loss=den[i]-y[i];out[k]=dict(loss=loss.tolist(),pred=pred[i].tolist(),truth=truth.tolist(),ppl=float(np.exp(loss.mean())),correct=int(sum(pred[i]==truth)))
 print(k,out[k]['ppl'],out[k]['correct'])
Path('language.json').write_text(json.dumps(out))
