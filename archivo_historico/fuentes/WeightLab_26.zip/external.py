from core26 import *
def dataset():
 from tokenizers import Tokenizer
 from getext import p,hashlib
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='4aa8d02cd17c719165fc8a7887fddd641f43fcafa4b1c806ca8abc31fabdb226'
 tok=Tokenizer.from_file('tokenizer.json');rows=[];idx=[]
 for i,s in enumerate(p.read_text().splitlines()):
  if i<1000:continue
  t=json.loads(s)['text'].strip();ids=tok.encode(t).ids
  if len(ids)>=33 and tok.encode(' '+t.split()[-1]).ids==ids[-1:]:
   rows.append(ids[-33:]);idx.append(i)
  if len(idx)==512:break
 assert len(idx)==512
 np.save('ext_indices.npy',idx)
 return np.array(rows)
if __name__=='__main__':
 ids=dataset()
 for key in ['wl400','wl350','wl250','negative','wl325','fp']:
  if key=='negative':m=Chosen('negative')
  elif key=='fp':m=Model(70,'fp')
  else:m=Fresh(key)
  m=cache(m)
  H=np.vstack([m.hidden(b).reshape(len(b),32,512)[:,-1] for b in np.array_split(ids,16)])
  head=np.vstack([w for i,w in m.stream('embed_out.weight')])
  if hasattr(m,'mapping'):head=head[m.mapping]
  z=H@head.T;y=ids[:,-1];loss=logsumexp(z,axis=1)-z[np.arange(len(y)),y]
  pred=z.argmax(1);print(key,float(np.exp(loss.mean())),sum(pred==y),flush=True)
  np.savez(key+'_external.npz',loss=loss,pred=pred,target=y)
