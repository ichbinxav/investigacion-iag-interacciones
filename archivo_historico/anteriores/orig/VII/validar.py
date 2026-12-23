import json,subprocess
from estudio import optimize
import numpy as np
rng=np.random.default_rng(905)
a=[(m['weights'],m['errors']) for m in json.load(open('datos.json'))['models']]
for i in range(100):
 w=rng.integers(-100,101,2+i)
 a.append((w,optimize(w)[0]))
s=''.join(str(len(w))+' '+' '.join(map(str,w))+'\n' for w,_ in a)
p=subprocess.run(['./pila'],input=s,text=True,capture_output=True,check=True)
lines=p.stdout.splitlines();assert len(lines)==len(a)
for line,(_,ref) in zip(lines,a):assert list(map(int,line.split()))==list(ref)
print(len(a),'curves OK');print(p.stderr)
