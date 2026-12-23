import numpy as np
import json
rng=np.random.default_rng(30)
# Discover a scoring rule for choosing local bit flips on XOR constraint systems.
# Train and test on independently generated satisfiable instances.
def instances(count):
 out=[]
 for _ in range(count):
  A=np.zeros((48,24),dtype=np.int16)
  for row in A: row[rng.choice(24,3,replace=False)]=1
  b=A@rng.integers(0,2,24)%2
  out.append((A,b,rng.integers(0,2,24)))
 return out
train=instances(20); test=instances(100)
def run(data,w):
 solved=steps=0; residual=[]
 for A,b,start in data:
  x=start.copy(); r=(A@x-b)%2; degree=A.sum(0); age=np.zeros(24)
  for t in range(150):
   if not r.any(): break
   bad=A.T@r; good=degree-bad
   features=np.array([bad,good,bad/(degree+1),age/(t+1)])
   j=np.argmax(w@features); x[j]^=1; r^=A[:,j]; age+=1; age[j]=0
  solved+=int(not r.any()); steps+=t+1; residual.append(int(r.sum()))
 return [solved,steps/len(data),float(np.mean(residual))]
base=np.array([1.,-1.,0.,0.]); candidates=[base]+[rng.normal(size=4) for _ in range(40)]
ranked=sorted([(run(train,w),i) for i,w in enumerate(candidates)],key=lambda p:(-p[0][0],p[0][2],p[0][1]))
w=candidates[ranked[0][1]]
result={'training_candidates':len(candidates),'weights':w.tolist(),'baseline_test':run(test,base),'selected_test':run(test,w),'test_count':len(test),'metrics':['solved','mean_iterations','mean_unsatisfied_constraints']}
print(json.dumps(result,indent=2));open('/mnt/data/iag_q30_results.json','w').write(json.dumps(result,indent=2))
