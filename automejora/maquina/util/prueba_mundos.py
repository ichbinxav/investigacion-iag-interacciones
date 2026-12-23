import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import numpy as np, mundos_practica as W
t=time.time(); r=np.random.default_rng(1); n=0; fuera=0
for v in range(8): L=W.vida(v,0)[1]; assert len(L)==6 and not any(W.en_lenguaje(T) for T in L) and not any(W.igual(L[i],L[j]) for i in range(6) for j in range(i))
print('8 bibliotecas: 6 operaciones distintas y fuera del lenguaje; segundos',round(time.time()-t,1))
x,y,z=W.R3.T; print('reconoce lo que SI esta en el lenguaje:',[W.en_lenguaje(np.array(q%5).reshape(5,5,5)) for q in ((x+1)*(y+z),np.maximum(x,y)*z+2,np.where(x>=2,y+z,x*z))],'y lo que no:',W.en_lenguaje(r.integers(0,5,(5,5,5))))
A=L[0]; print('igual:',W.igual(A,A.transpose(1,2,0)),W.igual((A.transpose(2,0,1)*-1+3+(x*2+y).reshape(5,5,5))%5,A),W.igual(L[1],L[2]))
t=time.time(); T,L,vi=W.vida(1,20); C=W.cerca(1,L,vi); print('vida de 20',round(time.time()-t,1),'s; vistas',len(vi),'; otra vida',W.ajena_a(1,L,range(2,12),20)); [W.sexto(1,L,q,6) for q in W.SEXTO]
