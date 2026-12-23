from external import *
ids=dataset()
for key in ["wl345"]:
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
