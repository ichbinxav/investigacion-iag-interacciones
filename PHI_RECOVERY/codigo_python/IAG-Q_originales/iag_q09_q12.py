import numpy as np
from scipy.linalg import qr
from scipy.optimize import minimize_scalar
from itertools import product
import json
rng=np.random.default_rng(42)
# Q09: local Hamiltonian learning from exact initial derivatives, using product Pauli eigenstates.
I=np.eye(2); X=np.array([[0,1],[1,0]]); Y=np.array([[0,-1j],[1j,0]]); Z=np.diag([1,-1]); P=[I,X,Y,Z]
# expectation of Pauli strings on product eigenstates, commutator via local multiplication
mul={}
for a,b in product(range(4),repeat=2):
 for c in range(4):
  phase=np.trace(P[c]@P[a]@P[b])/2
  if abs(phase)>.5: mul[a,b]=(c,phase); break
n=8
terms=[]
for i in range(n):
 for a in range(1,4): terms.append(tuple(a if j==i else 0 for j in range(n)))
for i in range(n-1):
 for a,b in product(range(1,4),repeat=2): terms.append(tuple(a if j==i else b if j==i+1 else 0 for j in range(n)))
# single-site observables and random product preparations
rows=[]
for _ in range(40):
 axes=rng.integers(1,4,n); signs=rng.choice([-1,1],n)
 for i in range(n):
  for o in range(1,4):
   row=[]
   for p in terms:
    c,ph=mul[p[i],o]; s=p[:i]+(c,)+p[i+1:]
    e=np.prod([1 if a==0 else signs[j] if a==axes[j] else 0 for j,a in enumerate(s)])
    row.append(float(np.real(1j*(ph-ph.conjugate())*e)))
   rows.append(row)
A=np.array(rows); _,_,piv=qr(A.T,pivoting=True,mode='economic'); rank=np.linalg.matrix_rank(A); B=A[piv[:rank]]
C=rng.normal(size=(len(terms),100)); C*=rng.random(C.shape)<.1
err=np.max(np.abs(np.linalg.lstsq(B,B@C,rcond=None)[0]-C))
# Q10: analytic bias/noise proxy optimum versus grid
N=100000; a,b=1.,1.; f=lambda t:a*t**4+b/(N*t*t); t=(b/(2*a*N))**(1/6); opt=minimize_scalar(f,bounds=(.001,1),method='bounded')
# Q11: exact MPS representation of GHZ, verify amplitudes for 12 qubits
nq=12; first=np.zeros((1,2,2)); middle=np.zeros((2,2,2)); last=np.zeros((2,2,1))
for s in range(2): first[0,s,s]=1/np.sqrt(2); middle[s,s,s]=1; last[s,s,0]=1
amps=[]
for bits in product(range(2),repeat=nq):
 v=first[:,bits[0],:]
 for bit in bits[1:-1]: v=v@middle[:,bit,:]
 amps.append((v@last[:,bits[-1],:]).item())
truth=np.zeros(2**nq); truth[[0,-1]]=1/np.sqrt(2)
# Q12: synthesize Bell preparation from finite gate grammar by exhaustive search
H=np.array([[1,1],[1,-1]])/np.sqrt(2); cx=np.array([[1,0,0,0],[0,1,0,0],[0,0,0,1],[0,0,1,0]])
gates={'H0':np.kron(H,I),'H1':np.kron(I,H),'X0':np.kron(X,I),'X1':np.kron(I,X),'CX01':cx}; start=np.array([1.,0,0,0]); target=np.array([1.,0,0,1])/np.sqrt(2); found=None; tested=0
for depth in range(3):
 for seq in product(gates,repeat=depth):
  v=start
  for g in seq:v=gates[g]@v
  tested+=1
  if abs(np.vdot(target,v))**2>1-1e-12:found=seq;break
 if found:break
out={'Q09':{'terms':len(terms),'candidate_rows':len(A),'rank':int(rank),'max_error':float(err),'systems':100},'Q10':{'analytic_t':t,'numeric_t':opt.x,'proxy_mse':f(t)},'Q11':{'qubits':nq,'dense_entries':2**nq,'mps_entries':first.size+last.size+(nq-2)*middle.size,'max_error':float(np.max(np.abs(truth-amps)))},'Q12':{'sequence':found,'tested':tested}}
print(json.dumps(out,indent=2));open('/mnt/data/iag_q09_q12_results.json','w').write(json.dumps(out,indent=2))
