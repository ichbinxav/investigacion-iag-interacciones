import numpy as np,json,itertools
x=np.load('potencia.npy');t=np.load('muestra.npz')['audit']
L=len(x);bad=np.r_[0,np.cumsum(x<0)]
def make(i,j):
 a=np.arange(i+22,j-60);a=a[bad[a+61]==bad[a-22]]
 a=np.setdiff1d(a,t)
 c=np.zeros(len(a),dtype=int)
 for h in range(22):c=2*c+(x[a-h-1]>1000)
 return c
U=make(L//5,L*4//5);F=make(L*4//5,L)
assert len(U)==1221900
ids=np.unique(np.r_[U,F]>>10)
D=json.load(open('pesos.json'))['triples']
# Direct independent evaluation by Hadamard transform
A=np.zeros((len(ids),1024),dtype='i8')
for e,w in zip(D['edges'],D['weights'][1:]):
 v=w[2];key=0
 for i in e:
  if i<12:v=v*(2*((ids>>(11-i))&1)-1)
  else:key+=1<<(21-i);v=-v
 A[:,key]+=v
for b in range(10):
 B=A.reshape(len(ids),-1,2,1<<b)
 l=B[:,:,0].copy();r=B[:,:,1].copy();B[:,:,0]=l+r;B[:,:,1]=l-r
A=A.reshape([len(ids)]+[2]*10)
def compact(C):
 c,cnt=np.unique(C,return_counts=True)
 return (np.searchsorted(ids,c>>10),)+tuple((c>>i)&1 for i in range(9,-1,-1)),cnt
us=compact(U);fs=compact(F)
def val(d,group):
 I,cnt=group;v=d[I]
 p=np.argsort(v);k=np.searchsorted(np.cumsum(cnt[p]),np.ceil(.99*cnt.sum()))
 return (v[p[k]]/2000,cnt[v>600000].sum()/cnt.sum(),v.max()/2000)
def check(a):
 lo=A.min(axis=a,keepdims=True);hi=A.max(axis=a,keepdims=True)
 d=np.broadcast_to(hi-lo,A.shape)
 return val(d,us),val(d,fs)
print('pair',check((7,9)))
V=[check(a) for a in itertools.combinations(range(1,11),3)]
for i in [0,1]:print('trios',len(V),min(v[i][0] for v in V),min(v[i][1] for v in V))
