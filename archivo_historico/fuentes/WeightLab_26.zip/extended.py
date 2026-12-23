from core26 import *
from tokenizers import Tokenizer
from getext import p,hashlib
assert hashlib.sha256(p.read_bytes()).hexdigest()=='4aa8d02cd17c719165fc8a7887fddd641f43fcafa4b1c806ca8abc31fabdb226'
tok=Tokenizer.from_file('tokenizer.json')
old=set(np.r_[np.load('ext_indices.npy'),np.load('fresh_indices.npy')])
rows=[];idx=[]
for i,s in enumerate(p.read_text().splitlines()):
 if i in old or i<4000:continue
 ids=tok.encode(json.loads(s)['text'].strip()).ids
 if len(ids)>=65:rows.append(ids[-65:]);idx.append(i)
 if len(rows)==256:break
assert len(rows)==256
np.save('long.npy',rows);np.save('long_indices.npy',idx)
for k in ['wl400','wl350','wl300','wl345','fp','wl250']:
 m=cache(Model(70,'fp') if k=='fp' else Fresh(k))
 score(m,k,'long')
 del m
