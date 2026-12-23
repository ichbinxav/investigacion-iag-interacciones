from model import *
import resource
from pathlib import Path
ids=np.load('new.npy')
freq=np.load('freq.npy')
def run(tag):
 m=Model(70,tag)
 t=time.perf_counter()
 h=np.vstack([m.hidden(b) for b in np.array_split(ids,4)])
 sec=time.perf_counter()-t
 y=ids[:,1:].ravel()
 if hasattr(m,'mapping'):y=m.mapping[y]
 ref=np.load('teacher.npy') if tag!='fp' else h
 if tag=='fp':np.save('teacher.npy',h)
 tchr=Model(70,'fp')
 raw=np.memmap(tchr.path,mode='r',dtype='<f2',offset=tchr.idx['embed_out.weight'][0][2],shape=(50304,512))
 order=np.argsort(m.mapping) if hasattr(m,'mapping') else np.arange(50304)
 result=[]
 for j in range(0,len(y),512):
    labels=y[j:j+512];n=len(labels)
    tden=np.full(n,-np.inf);den=tden.copy();mx=den.copy();tx=den.copy()
    pred=np.zeros(n,int);orig=pred.copy();truth=np.zeros(n);gap=truth.copy()
    for i,w in m.stream('embed_out.weight'):
        z=h[j:j+n]@w.T;v=ref[j:j+n]@raw[order[i:i+len(w)]].astype('f').T
        ix=np.where((labels>=i)&(labels<i+len(w)))[0];truth[ix]=z[ix,labels[ix]-i]
        den=np.logaddexp(den,logsumexp(z,axis=1));nt=np.logaddexp(tden,logsumexp(v,axis=1))
        gap=gap*np.exp(tden-nt)+(np.exp(v-nt[:,None])*(v-z)).sum(1)
        tden=nt
        pred=np.where(z.max(1)>mx,z.argmax(1)+i,pred);mx=np.maximum(mx,z.max(1))
        orig=np.where(v.max(1)>tx,v.argmax(1)+i,orig);tx=np.maximum(tx,v.max(1))
    result.append(np.stack((den-truth,pred==labels,np.exp(mx-den),gap+den-tden,pred==orig),axis=1))
 a=np.vstack(result);np.save(tag+'_data.npy',a)
 mask=freq[ids[:,1:].ravel()]<=5
 stats=dict(tag=tag,n=m.total,bytes=m.bytes,bpw=8*m.bytes/m.total,ppl=np.exp(a[:,0].mean()),acc=a[:,1].mean(),confidence=a[:,2].mean(),kl=a[:,3].mean(),match=a[:,4].mean(),rare_n=int(mask.sum()),rare_ppl=np.exp(a[mask,0].mean()),hidden_seconds=sec,rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 print(stats,flush=True);json.dump(stats,open(tag+'_new.json','w'))

if __name__=='__main__':run(sys.argv[1])
