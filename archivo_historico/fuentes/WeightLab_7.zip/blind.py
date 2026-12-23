from frozen import *
ids=np.load('blind.npy');m=Frozen()
for t in ('safe','frozen','g4'):
 if t=='frozen':
  X=np.vstack([m.hidden(b) for b in np.array_split(ids,7)]);np.save('blindStates',X)
 else:
  s=Model(70,t);a=[s.eval(b) for b in np.array_split(ids,7)];r=np.concatenate([b['loss'] for b in a]);np.save(t+'blind',r);print(t,np.exp(r.mean()),np.mean([b['accuracy'] for b in a]),flush=True)
