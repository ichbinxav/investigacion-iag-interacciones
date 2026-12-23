from pathlib import Path
import numpy as np
from tokenizers import Tokenizer
from getext import p,hashlib
import json,re
import eval6
assert hashlib.sha256(p.read_bytes()).hexdigest()=='4aa8d02cd17c719165fc8a7887fddd641f43fcafa4b1c806ca8abc31fabdb226'
tok=Tokenizer.from_file('tokenizer.json');ids=[]
for segment in re.split(r'(?<=\S)(?= *\n)',Path('wikitext-test.txt').read_text()):ids.extend(tok.encode(segment).ids)
a=np.linspace(0,len(ids)-129,64,dtype=int)
offsets=(3*a[:-1]+a[1:])//4
assert min(offsets-a[:-1])>=129 and min((a[:-1]+a[1:])//2-offsets)>=129
H=np.array([ids[i:i+129] for i in offsets])
a=[]
for line in p.read_text().splitlines():
 t=json.loads(line)['text'].strip();ids=tok.encode(t).ids
 if len(ids)>=33 and len(tok.encode(' '+t.split()[-1]).ids)==1 and ids[-1]==tok.encode(' '+t.split()[-1]).ids[0]:
    a.append(ids[-33:])
 if len(a)==1792:break
assert len(a)==1792
E=np.array(a[768:])
np.save('repeat.npy',H)
for t in ('safe','c124','level3'):
 with open('70_'+t+'.bin','rb') as f:print(t,hashlib.file_digest(f,'sha256').hexdigest(),flush=True)
exec(Path('eval6.py').read_text().split("if __name__")[0].replace("ids=np.load('hold.npy');ext=np.load('ext6.npy')","ids=H;ext=E").replace('_hold.npy','_confirm.npy').replace('512','1024').replace('32,-1','32,-1'))
for t in ('safe','c124','level3'):run(t)
