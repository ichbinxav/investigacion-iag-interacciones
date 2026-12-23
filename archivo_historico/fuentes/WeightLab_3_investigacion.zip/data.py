import pyarrow.parquet as pq,numpy as np,sys
from tokenizers import Tokenizer
tok=Tokenizer.from_file(sys.argv[1])
for split in ['validation','test']:
 s='\n\n'.join(pq.read_table(split+'.parquet')['text'].to_pylist())
 ids=tok.encode(s).ids
 print(split,len(ids))
 a=np.array([ids[i:i+129] for i in np.linspace(0,len(ids)-129,64,dtype=int)])
 if split=='validation':
  np.save('cal.npy',a[:12]);np.save('dev.npy',a[20:28])
 else:
  np.save('test.npy',a[:24]);np.save('extra.npy',a[24:48])
