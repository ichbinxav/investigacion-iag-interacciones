from tokenizers import Tokenizer
from getext import p,hashlib
import numpy as np,json,re
from pathlib import Path
assert hashlib.sha256(p.read_bytes()).hexdigest()=='4aa8d02cd17c719165fc8a7887fddd641f43fcafa4b1c806ca8abc31fabdb226'
tok=Tokenizer.from_file('tokenizer.json');ids=[]
for segment in re.split(r'(?<=\S)(?= *\n)',Path('wikitext-test.txt').read_text()):ids.extend(tok.encode(segment).ids)
a=np.linspace(0,len(ids)-129,64,dtype=int)
b=(3*a[:-1]+5*a[1:])//8
for z in [a,(a[:-1]+a[1:])//2,(3*a[:-1]+a[1:])//4]:
 assert abs(z[:,None]-b).min()>=129
np.save('fresh7.npy',np.array([ids[i:i+129] for i in b]))
a=[]
for line in p.read_text().splitlines():
 t=json.loads(line)['text'].strip();ids=tok.encode(t).ids
 if len(ids)>=33 and len(tok.encode(' '+t.split()[-1]).ids)==1 and ids[-1]==tok.encode(' '+t.split()[-1]).ids[0]:a.append(ids[-33:])
 if len(a)==2304:break
assert len(a)==2304
np.save('ext7.npy',a[1792:])
