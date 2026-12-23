"""Tope de por_grupos: L(n) preguntas universales; quitar un grupo de k>=4 columnas quita >=1. Y Lindstrom descifra en todo tamano."""
import sys,random
sys.argv=[sys.argv[0],*sys.argv[1:]]
from importlib.util import spec_from_file_location,module_from_spec
sp=spec_from_file_location('b','b_olvida.py');b=module_from_spec(sp);sp.loader.exec_module(b)
q=lambda n:b.LIN(n).q if n else 0
assert all(q(n)-q(n-k)>=1 for n in range(4,65) for k in range(4,n+1));print('ahorro >=1 en todo n<=64, k>=4; con k=3 falla en',[n for n in range(3,65) if q(n)==q(n-3)])
r=random.Random(5);t=peor=0
for _ in range(1500):
    ids=r.sample(range(64),64);g=[];i=0
    while i<64:k=r.randint(1,12);g.append(sum(1<<j for j in ids[i:i+k]));i+=k
    rows=tuple((sum(x for x in g if r.random()<.3))^(sum(1<<r.randrange(64) for _ in range(1)) if r.random()<r.choice([0,.05,.5]) else 0) for _ in range(16))
    M=b.Meter(b.oracle(rows));assert b.por_grupos(M,64,16,g)==rows;peor=max(peor,M.calls);t+=1
print('casos',t,'peor',peor,'tope',q(64)+1)
