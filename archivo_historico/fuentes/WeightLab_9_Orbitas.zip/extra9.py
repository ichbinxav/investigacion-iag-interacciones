from tokenizers import Tokenizer
from pathlib import Path
import numpy as np,sys,hashlib
text=Path(sys.argv[1]).read_text()
assert hashlib.sha256(text.encode()).hexdigest()=='696cca6b65a171b0a358a4be6732cdfdf2dd6164a32e20fd70e3c13fc4dfae83'
def grams(t):
 return {tuple(row[j:j+24]) for row in t for j in range(len(row)-23)}
seen=set()
for k in ['cal7','test7','test']:seen.update(grams(np.load(k+'.npy')))
ids=Tokenizer.from_file('tokenizer.json').encode(text[500000:],add_special_tokens=False).ids
rows=[]
for a,b in zip(np.linspace(0,len(ids),17,dtype=int)[:-1],np.linspace(0,len(ids),17,dtype=int)[1:]):
 for i in range(a,b-129,129):
    row=ids[i:i+129];g=grams([row])
    if not g&seen:rows.append(row);seen.update(g);break
assert len(rows)==16
np.save('extra.npy',np.array(rows,dtype=np.int32))
