from adaptive import *
def verify(split,n):
 ids=np.load(split+'.npy')[:n];m=Sealed();t=np.fromfile('adaptive.fix','<f4')
 # features require internal vocabulary order
 h=m.hidden(ids);W=np.vstack([w for i,w in m.stream(K)])
 y=m.mapping[ids[:,1:].ravel()]
 loss=[]
 for j in range(0,len(h),256):
  z=base(m,h[j:j+256],W);mult=(features(z)@t).astype('f')
  v=y[j:j+256];ii=np.arange(len(v));r=z*mult[:,None]
  loss.append(logsumexp(r,1)-mult*z[ii,v])
 d=np.concatenate(loss).reshape(-1,128).mean(1)
 target=np.load(split+'_adaptive.npy')[1,:len(ids)]
 np.testing.assert_allclose(d,target,atol=.0002)
 print('checked',split,len(d),np.max(np.abs(d-target)))
if __name__=='__main__':verify('audit',2)
