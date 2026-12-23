from dictionary import *
from rates16 import rate
z=np.load('head17.npz')
r=json.load(open('results17.json'))['results']
n=7615616512
size=rate('protected')[0]+os.stat('gated.npz').st_size+os.stat('gate.npy').st_size
ix=np.load('cols.npy')
head=len(ix)*152064*2+os.stat('cols.npy').st_size
mem=os.stat('dict17.npz').st_size
print('Base',size,'protected columns',head,'dictionary',mem)
for k,c in [('no_memory',0),('protect40',head),('n16384',mem),('fp16',mem+4*128*16384),('hybrid',mem+head),('route',mem),('neural',mem+head+os.stat('gate1.npz').st_size)]:
 s=size+c+4096
 print(k,s,'bytes',s*8/n,'bpw')
 assert s*8<=2.5*n
p=np.load('neural_p.npy')
assert np.isclose(np.exp(-np.log(p).mean()),r['neural']['test'])
labels=targets[264:];raw=z['pred'][:,264:]
print('model top1 counts',np.sum(raw==labels,axis=1))
print('test targets found in dictionary',np.isin(labels,Y).sum(),len(labels))
print('true labels with same preceding token in dictionary',sum(any((np.load('train.npy')[:,:-1].ravel()==x)&(Y==y)) for x,y in zip(ids[-6:,:-1].ravel(),labels)))
print('top 40 channels',ix)
experts=[*z['probs']]+[np.load(f'probe{l}.npz')['A'] for l in [0,3,13,27]]
def oracle(xs):
 v=np.max([x[264:,0] for x in xs],axis=0)
 return np.exp(-np.log(v).mean())
print('oracle 6',oracle(experts))
for n,kind in [(1024,'int8'),(4096,'int8'),(16384,'fp')]:
 experts.extend(get(l,kind,n)[0] for l in [0,3,13,27])
print('oracle 18',oracle(experts))
