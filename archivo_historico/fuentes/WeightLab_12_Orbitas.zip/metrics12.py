"""Measure signed gradient responses for the alternative byte streams.
Archive only the statistics needed to repeat allocation, not transient tensors."""
from fit12 import *
from path11 import commonfiles
def format12():
 from path11 import fmt
 put(out/'format.json',json.dumps(dict(fmt,version=12),sort_keys=True).encode())
def rates12():
 format12()
 common={}
 for name in commonfiles():
  f=out/name;common[name]=[f.stat().st_size,hashlib.file_digest(f.open('rb'),'sha256').hexdigest()]
 body={};records=[]
 for l in range(28):
  t0=time.monotonic()
  with np.load(A/f'grad{l}.npz') as deriv:
   for k in names(l):
    with np.load(A/(k+'.npz')) as file:
     m,d=int(file['m']),int(file['d'])
     prior=file['prior'].astype('d')
     stats=file['stats']
     guide=file['rates']
    assert [m,d]==info[k+'.weight'][3] and stats.shape==(d//512,2,6)
    assert np.array_equal(deriv['coordinates'],sample_idx)
    gg=deriv[k].copy()
    assert gg.shape==(64,m) and np.isfinite(gg).all()
    # Row-wise responses of the signed VJP. Odd coordinates held back for cancellation checks.
    allerr=np.memmap(A/(k+'.err'),'<f2','r',shape=(d//512,2,64,m))
    sizes=[]
    with open(BANK/(k+'.pair'),'rb') as f:
     assert struct.unpack('<II',f.read(8))==(d,m)
     assert np.array_equal(np.sort(np.frombuffer(f.read(2*d),'<u2')),np.arange(d))
     headsum=8+2*d+4*(d//512)
     for j in range(len(prior)):
      aa,bb=struct.unpack('<II',f.read(8))
      assert (aa,bb)==tuple(stats[j,:,0]) and 0<aa<=bb
      f.seek(aa+bb,1);sizes.append([aa,bb])
      h=allerr[j].astype('f')*stats[j,:,5].astype('f')[:,None,None]
      assert np.isfinite(h).all()
      recomputed=np.square(h).sum(axis=(1,2),dtype='d')
      np.testing.assert_allclose(recomputed,stats[j,:,2],rtol=0.001,atol=1.e-26)
      product=h*gg[None,:,:]
      fisher=np.square(product).sum(axis=2,dtype='d')
      vector=product.sum(axis=2,dtype='d')
      records.append((k,l,j,m*512,prior[j],stats[j,:,:5],guide[j],fisher,vector))
     assert f.tell()==(BANK/(k+'.pair')).stat().st_size
    body[k]=dict(d=d,m=m,fixed=headsum,sizes=sizes)
    del allerr
  print('metrics',l,len(records),round(time.monotonic()-t0,2),flush=True)
 assert sum(r[3] for r in records)==6525288448
 meta=dict(common=common,body=body,parameters=P,max_bytes=CAP)
 json.dump(meta,open('bytes12.json','w'),indent=1)
 np.savez('features12.npz',**dict(zip(('key','layer','stripe','n','prior','stats','guide','fisher','vector'),map(np.array,zip(*records)))))
if __name__=='__main__':rates12()
