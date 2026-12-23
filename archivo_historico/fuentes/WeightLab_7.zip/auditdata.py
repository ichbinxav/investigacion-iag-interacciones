from tokenizers import Tokenizer
from pathlib import Path
import numpy as np,re
tok=Tokenizer.from_file('tokenizer.json')
for part in ['validation','test']:
 ids=[]
 for segment in re.split(r'(?<=\S)(?= *\n)',Path('wikitext-'+part+'.txt').read_text()):ids.extend(tok.encode(segment).ids)
 a=np.linspace(0,len(ids)-129,64,dtype=int)
 if part=='test':
  assert np.array_equal(np.array([ids[i:i+129] for i in (a[:-1]+a[1:])//2]),np.load('hold.npy'))
  pos=((3*a[:-1]+a[1:])//4)[1::2]
 else:
  assert np.array_equal(np.array([ids[i:i+129] for i in a[:12]]),np.load('cal.npy'))
  pos=a[28:]
 np.save('audit' if part=='test' else 'more',np.array([ids[i:i+129] for i in pos]))
 print(part,len(ids),len(pos))
