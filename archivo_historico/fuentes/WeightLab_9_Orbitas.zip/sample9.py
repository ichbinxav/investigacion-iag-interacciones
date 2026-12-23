from pathlib import Path
import numpy as np,sys,json,hashlib
from lexicon import *
p1,p2=map(Path,sys.argv[1:]);t=Tokenizer.from_file('tokenizer.json');_,M,C=lex();rows=[];info={}
for f in sorted([*p1.glob('*.txt'),*p2.glob('*.txt')],key=lambda p:p.stem):
 txt='\n'.join(line[8:].removeprefix(' ') for line in f.read_text().splitlines() if line.startswith('# text ='))
 ids=t.encode(txt,add_special_tokens=False).ids
 assert len(ids)>2*129
 ix=np.linspace(0,len(ids)-129,2,dtype=int);a=np.array([ids[k:k+129] for k in ix])
 rows.extend(a)
 info[f.stem]=dict(sha256=hashlib.sha256(f.read_bytes()).hexdigest(),starts=ix.tolist(),tokens=len(ids),pending=int((M[a[:,:-1]]>0).sum()),touch=int(np.isin(a,np.load('rows.npy')).sum()))
assert len(rows)==32 and len(set(tuple(r) for r in rows))==32
np.save('ud9.npy',np.array(rows));json.dump(info,open('ud9.json','w'),indent=2)
