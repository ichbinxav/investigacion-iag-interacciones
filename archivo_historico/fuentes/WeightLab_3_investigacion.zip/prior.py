import pyarrow.parquet as pq,numpy as np,sys
from tokenizers import Tokenizer
tok=Tokenizer.from_file(sys.argv[1])
freq=np.zeros(50304,dtype='int64')
d=pq.read_table('train.parquet')['text'].slice(0,8000).to_pylist()
for i in range(0,len(d),100):
 ids=tok.encode('\n\n'.join(d[i:i+100])).ids
 freq+=np.bincount(ids,minlength=50304)
np.save('freq.npy',freq)
print(freq.sum(),(freq>0).sum(),np.sort(freq)[::-1].cumsum()[[1023,2047,4095,8191,16383,32767,50000]]/freq.sum())
