from tokenizers import Tokenizer
from pathlib import Path
import numpy as np,re
tok=Tokenizer.from_file('tokenizer.json');ids=[]
for segment in re.split(r'(?<=\S)(?= *\n)',Path('wikitext-test.txt').read_text()):ids.extend(tok.encode(segment).ids)
a=np.linspace(0,len(ids)-129,64,dtype=int)
pos=(a[:-1]+3*a[1:])//4
assert np.diff(a).min()>520
np.save('blind',np.array([ids[i:i+129] for i in pos]))
print(len(pos),np.diff(a).min())
