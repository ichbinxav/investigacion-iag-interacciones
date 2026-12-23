from prune7 import *
d=np.load('mass_pkg25_joint.npz');a=np.array(json.load(open('head_pkg25_joint.json'))['choices'])
r=run(d['Z'],d['H'],np.ones((50,8)),50,a,rounds=10,verbose=True)
json.dump(r,open('simple7.json','w'))
