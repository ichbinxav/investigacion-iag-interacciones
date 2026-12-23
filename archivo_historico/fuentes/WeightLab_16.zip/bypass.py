from body16 import *
from rates16 import rate,n
from scipy.special import softmax
def get(i):return np.load(f's{i}.npz')['x']
def unit(x):return x/np.sqrt((x*x).mean(-1,keepdims=True)+1e-6)
def half(x):return x.astype('f2').astype('f')
def projection(X,Y,m,name):
 # centered dual ridge with intercept
 X=half(X/np.float32(np.sqrt(X.shape[1])))
 keys=X[:m]
 K=X@keys.T
 G=K-K[:m].mean(0)-K.mean(1)[:,None]+K[:m].mean()
 center=half(Y[:m].mean(0))
 dual=half(np.linalg.solve(G[:m]+.12*np.eye(m),Y[:m]-center))
 np.savez(name+'.npz',keys=keys.astype('f2'),center=center.astype('f2'),dual=dual.astype('f2'))
 return G@dual+center
def build():
 last=get(27);w=np.load('norm.npy')
 F=unit(last)*w
 o={k:y[M:] for k,y in zip(('bf16','q4','low','protected'),F)}
 E=np.hstack([unit(get(i)[3]) for i in range(4)])
 X=unit(last[3]);Y=unit(last[0])
 # Four blocks as an alternative route
 def put(name,y):o[name]=y[M:]*w
 put('constant',np.tile(Y[:M].mean(0),(N,1)))
 put('early48',projection(E,Y,48,'early48'))
 put('early216',projection(E,Y,M,'early216'))
 put('late216',projection(X,Y,M,'late216'))
 put('unbounded',X+projection(E,Y-X,M,'unbounded'))
 # Channelwise skip + orthogonal residual, with centered covariance shrinkage
 A=X[:M]-X[:M].mean(0);C=Y[:M]-Y[:M].mean(0)
 g=half(((A*C).mean(0)/((A*A).mean(0)+.1)).clip(-2,2))
 np.save('gate.npy',g.astype('f2'))
 P=np.hstack([E,X])
 put('gated',g*X+projection(P,Y-g*X,M,'gated'))
 sizes={}
 for name in o:
  size=rate(name if name in ['bf16','q4','low'] else 'protected')[0]
  if name not in ('bf16','q4','low','protected','constant'):size+=os.stat(name+'.npz').st_size
  if name=='gated':size+=os.stat('gate.npy').st_size
  if name=='constant':size+=D*4
  sizes[name]=size*8/n
  if name not in ('bf16','q4'):assert sizes[name]<2.5
 json.dump(sizes,open('bits.json','w'),indent=2)
 return o
