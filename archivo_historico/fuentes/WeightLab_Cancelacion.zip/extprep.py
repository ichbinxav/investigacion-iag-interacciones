from tokenizers import Tokenizer
from getext import p,hashlib
import numpy as np,json
assert hashlib.sha256(p.read_bytes()).hexdigest()=='4aa8d02cd17c719165fc8a7887fddd641f43fcafa4b1c806ca8abc31fabdb226'
tok=Tokenizer.from_file('tokenizer.json')
a=[]
for line in p.read_text().splitlines():
 t=json.loads(line)['text'].strip()
 ids=tok.encode(t).ids
 if len(ids)>=33 and len(tok.encode(' '+t.split()[-1]).ids)==1 and ids[-1]==tok.encode(' '+t.split()[-1]).ids[0]:
    a.append(ids[-33:])
 if len(a)==256:break
assert len(a)==256
np.save('ext.npy',a)
