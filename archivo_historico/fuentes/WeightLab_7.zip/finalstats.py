from stats7 import *
print('Final scalar',np.fromfile('scale.fix','<f4'))
for parts in [['hold'],['fresh'],['blind'],['hold','fresh'],['hold','fresh','blind'],['fresh','blind']]:
 a=np.hstack([np.load('locked_'+p+'.npz')['loss'] for p in parts])
 acc=np.concatenate([np.load('locked_'+p+'.npz')['acc'] for p in parts]).mean()
 b=np.concatenate([s if p=='hold' else np.load('safe'+p+'.npy') for p in parts])
 g=np.concatenate([np.load('g4scores.npy' if p=='hold' else 'g4'+p+'.npy') for p in parts])
 summary(' '.join(parts)+' unscaled',loss(a[0]),b,acc)
 summary(' '.join(parts)+' locked',loss(a[1]),b,acc)
 summary(' '.join(parts)+' GPTQ',loss(a[1]),g,acc)
print('final',size+4,(size+4)*8/70426624)
