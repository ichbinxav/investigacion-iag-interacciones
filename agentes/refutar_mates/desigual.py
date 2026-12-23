"""Demandas desiguales al azar (0..9) en las 180 clases de 5 canales y en las de 4; más duplicados y (sin estrella, grupos) con mi minimax."""
import json,gzip,numpy as np,itertools as it
from scipy.optimize import linprog,milp,LinearConstraint
g=np.random.default_rng(8);n=mal=0
for m,k in((4,40),(5,40)):
    for l in gzip.open(f'../redondeo/clases{m}.jsonl.gz'):
        Q=json.loads(l)['Q'];A=np.array([[q>>i&1 for q in Q] for i in range(m)],float)
        for _ in range(k):
            w=g.integers(0,10,m);v=linprog(np.ones(len(Q)),A_ub=-A,b_ub=-w,method='highs').fun
            c=round(milp(np.ones(len(Q)),constraints=LinearConstraint(A,w,np.inf),integrality=np.ones(len(Q))).fun);n+=1;mal+=c!=int(np.ceil(v-1e-7))
print('demandas desiguales',n,'fallos',mal)
import sys;sys.path.insert(0,'.');sys.dont_write_bytecode=True
from minimax import *
sin=mx=0;X=list(it.product((0,1),repeat=2))
for A in fam(2):
    for f in(1,2):
        for k in range(1,16):
            S=[x for i,x in enumerate(X) if k>>i&1]
            if len(S)>1 and not star(S,2):sin+=1;mx+=Q(S,A,f)==C(A,2,f+1)+f
print('grupos m=2 sin estrella (|S|>1)',sin,'alcanzan el máximo',mx)
