from experiment import *
from tokenizers import Tokenizer
from hashlib import sha256
import sys
root=sys.argv[1]
src=MixRead(root,'mix')
text=Path(sys.argv[2]).read_text()
tok=Tokenizer.from_str(src.tokenizer.decode())
ids=np.array(tok.encode(text[:350000],add_special_tokens=False).ids,dtype=np.int32)
assert np.array_equal(ids[64*256:96*256].reshape(-1,256),np.load(root+'/test.npy'))
data=ids[96*256:112*256].reshape(16,256)
np.save('q/hold.npy',data)
class FB(Reader):
 def emb(self,rows):
    if isinstance(rows,slice):
        a=rows.start; start=a//8192*8192
        if start not in self.cache:self.cache={start:self.get('emb'+str(start))}
        return self.cache[start][a-start:rows.stop-start]
    out=np.empty((len(rows),self.cfg['hidden_size']),'f')
    for s in np.unique(rows//8192*8192):
        j=rows//8192*8192==s;out[j]=self.get('emb'+str(s))[rows[j]-s]
    return out
for tag in sys.argv[3:]:
    r=FB(root,'fb') if tag=='fb' else src if tag=='mix' else Reader(root,'wl4')
    r.cache={}
    t=time.time();h=forward(r,data);val=metrics(r,data,h)
    val['seconds']=time.time()-t
    print(tag,val['ppl'],val['acc'],val['seconds'],flush=True)
    json.dump(val,open('q/'+tag+'_hold.json','w'))
