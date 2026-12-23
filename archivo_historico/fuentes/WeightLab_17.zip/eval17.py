from head17 import *
def metric(a):
 p=a[216:,0].clip(1e-35)
 return dict(dev=float(np.exp(-np.log(p[:48]).mean())),test=float(np.exp(-np.log(p[48:]).mean())),window=(-np.log(p[48:]).reshape(6,24).mean(1)).tolist())
def mixture(p,q):
 grid=np.arange(0,1,.05)
 # select interpolation on development only
 s=min(grid,key=lambda v:-np.log(((1-v)*p[216:264,0]+v*q[216:264,0]).clip(1e-35)).mean())
 out=(1-s)*p+s*q
 return {**metric(out),'lambda':float(s)}
def evaluate():
 wait('head17.npz')
 head=np.load('head17.npz');p,h=head['probs']
 out={'no_memory':metric(p),'protect40':metric(h)}
 layers=[0,3,13,27]
 create_dict(layers)
 probes=[];features=[]
 for l in layers:
  z=np.load(f'probe{l}.npz');probes.append(z['A']);features.append(z['X'])
 weights=np.array([.25]*4)
 for n in (1024,4096,16384):
  d=sum(get(l,'int8',n)[0] for l in layers)/4
  out['n'+str(n)]=mixture(p,d)
  print(n,out['n'+str(n)],flush=True)
 out['fp16']=mixture(p,sum(get(l,'fp')[0] for l in layers)/4)
 out['hybrid']=mixture(h,sum(probes)/4)
 counts=np.bincount(Y,minlength=152064)/len(Y)
 out['unigram']=mixture(p,counts[Q])
 sim=np.stack([q[:,0] for q in features],1)
 best=np.argmax(sim,1)
 out['route']=mixture(p,np.stack(probes,axis=1)[np.arange(R),best])
 for i,l in enumerate(layers):out['layer'+str(l)]=mixture(p,probes[i])
 z=np.stack([p,h,*probes],1);s=np.hstack([*features,head['mx'].T])
 for mode in [False,True]:
  a,g=gate(z,s,mode);key='neural' if mode else 'fixed'
  out[key]=metric(a)
  np.save('weights_'+key+'.npy',g)
  print(key,g[264:].mean(0))
  if mode:np.save('neural_p.npy',a[264:,0])
 pref=['fixed','neural','hybrid','route','n16384','no_memory','protect40','fp16']
 best=min(pref,key=lambda k:out[k]['dev'])
 print('dev winner',best)
 base=rate('protected')[0]+os.stat('gated.npz').st_size+os.stat('gate.npy').st_size
 size=base+os.stat('dict17.npz').st_size+40*152064*2+os.stat('cols.npy').st_size+os.stat('gate1.npz').st_size+4096
 print('bytes combo',size,8*size/7615616512)
 assert size<=2379880160
 json.dump(dict(results=out,chosen=best,bytes=size),open('results17.json','w'),indent=2)
if __name__=='__main__':evaluate()
