from finalstats import *
for splits in [('audit',),('fresh','blind','audit'),('hold','fresh','blind','audit')]:
 ref=np.concatenate([s if k=='hold' else np.load('safe'+k+'.npy') for k in splits])
 a=np.hstack([np.load(k+'_adaptive.npy') for k in splits])
 summary('+'.join(splits)+' scalar',a[0],ref)
 summary('+'.join(splits)+' adaptive',a[1],ref)
 summary('adaptive vs scalar',a[1],a[0])
 print('threshold',np.exp(ref.mean())*1.022)
print('extra bytes',os.stat('adaptive.fix').st_size)
