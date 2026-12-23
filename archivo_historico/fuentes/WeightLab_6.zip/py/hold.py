from tokenizers import Tokenizer
from getext import p,hashlib
import numpy as np,json,re
from pathlib import Path
assert hashlib.sha256(p.read_bytes()).hexdigest()=='4aa8d02cd17c719165fc8a7887fddd641f43fcafa4b1c806ca8abc31fabdb226'
tok=Tokenizer.from_file('tokenizer.json');text=Path('wikitext-test.txt').read_text();ids=[]
for segment in re.split(r'(?<=\S)(?= *\n)',text):ids.extend(tok.encode(segment).ids)
a=np.linspace(0,len(ids)-129,64,dtype=int)
assert np.all(np.diff(a)>260)
assert np.array_equal(np.array([ids[i:i+129] for i in a]),np.vstack([np.load(x+'.npy') for x in ('test','extra','new')]))
np.save('hold.npy',np.array([ids[i:i+129] for i in (a[:-1]+a[1:])//2]))
a=[]
for line in p.read_text().splitlines():
 t=json.loads(line)['text'].strip();ids=tok.encode(t).ids
 if len(ids)>=33 and len(tok.encode(' '+t.split()[-1]).ids)==1 and ids[-1]==tok.encode(' '+t.split()[-1]).ids[0]:
    a.append(ids[-33:])
 if len(a)==768:break
assert len(a)==768
np.save('ext6.npy',a[256:])
