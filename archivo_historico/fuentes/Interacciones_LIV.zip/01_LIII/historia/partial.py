"""Small independent replay from raw test images, first block of each."""
from peak import *
a=pd.read_csv('peak.csv.gz')
for idx,ds in enumerate(['SVHN','CIFAR','Fashion']):
    k=1000 if ds=='CIFAR' else 0
    if ds=='Fashion':raw=load(ds)[k:k+500].reshape(-1,N)/255.
    else:
        col='img' if ds=='CIFAR' else 'image'
        p=next(pq.ParquetFile(src/(ds.lower()+'.parquet')).iter_batches(batch_size=k+500,columns=[col]))
        raw=np.stack([np.asarray(Image.open(io.BytesIO(row['bytes'])).convert('L')) for row in p.column(0).to_pylist()[k:]]).reshape(-1,N)/255.
    pred=ask(raw,design(np.random.default_rng(5202+idx)),np.random.default_rng(9500+idx).uniform(-eps,eps,raw.shape))
    ref=a[a.dataset==ds].sort_values('i').iloc[:500]
    for c in pred:assert np.allclose(pred[c],ref[c]),c
    print(ds,len(pred),pred.total.sum(),pred.after_miss.sum(),pred.after_spurious.sum(),flush=True)
