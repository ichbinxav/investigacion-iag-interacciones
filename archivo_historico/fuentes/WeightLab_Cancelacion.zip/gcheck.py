from model import *
m=Model(70,'g4')
a=[]
for b in np.array_split(np.load('hold.npy'),9):
 r=m.eval(b);a+=r['loss'];print(len(a),np.exp(np.mean(a)),flush=True)
np.save('g4scores',a)
