import numpy as np,glob,csv
with open('drift.csv','w') as f:
 w=csv.writer(f);w.writerow(['block','candidate','median_cos','p10_cos','median_norm_ratio','max_norm_ratio'])
 for i in range(len(glob.glob('layer*.npz'))):
  x=np.load('layer%d.npz'%i)['x'][:,48:]
  n=np.linalg.norm(x,axis=2)
  for j,k in enumerate(['uniform','geometry','mixed','shared','iter','sparse'],1):
   cs=(x[0]*x[j]).sum(1)/n[0]/n[j];r=n[j]/n[0]
   w.writerow([i,k,np.median(cs),np.quantile(cs,.1),np.median(r),np.max(r)])
