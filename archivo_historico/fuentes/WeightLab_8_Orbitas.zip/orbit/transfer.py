from pathlib import Path
import numpy as np,sys,json,hashlib
from lexicon import *
p=Path(sys.argv[1]);t=Tokenizer.from_file('tokenizer.json');_,M,C=lex();rows=[];info={}
for f in sorted(p.glob('*.txt')):
 txt='\n'.join(line[8:].removeprefix(' ') for line in f.read_text().splitlines() if line.startswith('# text ='))
 ids=t.encode(txt,add_special_tokens=False).ids
 assert len(ids)>8*65
 ix=np.linspace(0,len(ids)-65,8,dtype=int);a=np.array([ids[k:k+65] for k in ix])
 rows.extend(a)
 info[f.stem]=dict(sha256=hashlib.sha256(f.read_bytes()).hexdigest(),starts=ix.tolist(),tokens=len(ids),pending=int((M[a[:,:-1]]>0).sum()))
 print(f.stem,info[f.stem]['pending'])
assert len(rows)==64 and len(set(tuple(r) for r in rows))==64
np.save(p/'ud.npy',np.array(rows));json.dump(info,open('transfer_inputs.json','w'),indent=2)
