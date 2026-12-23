"""Independent reader for either a primary directory or a model with offsets."""
from reader11 import *
def sample12(directory,tok):
 cfg=json.load(open(directory/'config.json'));x=input_rows(directory,tok)
 p=directory/'delta12.bin'
 if p.exists():
  raw=p.read_bytes()
  assert struct.unpack_from('<8s6I',raw)==(b'WL12CV01',28,2,D,128,2,0)
  v=np.frombuffer(raw,'<f2',offset=32).reshape(28,2,D).astype('f')
 for l in range(28):
  tw=read_tiny(directory,l)
  x=block(x,l,tok.shape[1],tw,cfg,lambda k:read_array(directory,k))
  if p.exists():
   z=x.reshape(-1,tok.shape[1],D);g=np.sqrt(np.mean(z*z,-1,keepdims=True)+np.float32(1.e-6))
   z[:,0]+=g[:,0]*v[l,0];z[:,1:]+=g[:,1:]*v[l,1]
 return norm(x,tw['model.norm.weight'],1.e-6)
if __name__=='__main__':
 import sys
 from tokenizers import Tokenizer
 p=Path(sys.argv[1]);tk=Tokenizer.from_file(str(p/'tokenizer.json'))
 ids=tk.encode(sys.argv[2],add_special_tokens=False).ids
 x=sample12(p,np.array([ids]))
 print(tk.decode([int(np.argmax(np.hstack(list(logits(p,x[-1:])))))]))
