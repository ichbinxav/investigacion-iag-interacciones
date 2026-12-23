from frozen import *
ids=np.load('fresh.npy');m=Frozen()
for t in ('safe','frozen','g4'):
 if t=='frozen':
  X=np.vstack([m.hidden(b) for b in np.array_split(ids,4)]);np.save('freshStates',X)
 else:
  s=Model(70,t);a=[s.eval(b) for b in np.array_split(ids,4)];r=np.concatenate([b['loss'] for b in a]);np.save(t+'fresh',r);print(t,np.exp(r.mean()),np.mean([b['accuracy'] for b in a]),flush=True)
