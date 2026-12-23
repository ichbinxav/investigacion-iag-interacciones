import json,numpy as np
z=np.load('scores.npz');loss=z['loss'][:,2:];cal=z['loss'][:,:2]
names=['GPTQ','uniform','geometry','mixed','shared','iter','sparse']
assert np.isfinite(loss).all()
ref=loss[0]
print('lowest calibration loss among candidates:',names[1+cal[1:].mean((1,2)).argmin()])
print('test: name PPL delta_percent accuracy window_ppl')
for k,l,acc in zip(names,loss,z['acc'][:,2:]):
 print(k,np.exp(l.mean()),100*np.expm1(l.mean()-ref.mean()),acc.mean(),np.exp(l.mean(1)))
print('limit',np.exp(ref.mean())*1.02)
