from tokenizers import Tokenizer
import numpy as np
from pathlib import Path
tok=Tokenizer.from_file('tokenizer.json');text=Path('wikitext-test.txt').read_text();ids=[]
import re
for segment in re.split(r'(?<=\S)(?= *\n)',text):ids.extend(tok.encode(segment).ids)
a=np.array([ids[i:i+129] for i in np.linspace(0,len(ids)-129,64,dtype=int)])
assert np.array_equal(a[:24],np.load('test.npy')) and np.array_equal(a[24:48],np.load('extra.npy'))
np.save('new.npy',a[48:])
