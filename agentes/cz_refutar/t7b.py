import sys;sys.path.insert(0,sys.argv[1])
from agent import world,Meter,discover
tot=0
for n,d,k in ((7,3,'ind'),(5,4,'ind'),(4,4,'pairs'),(4,4,'chain')):
    c=l=0
    for s in range(710000,710030):
        step,_,m=world(s,n,d,k);a=Meter(step);discover(a,n,d,m);c+=a.calls;l+=m*n*n
    tot+=c;print(k,n,d,'consultas',c,'cota n^2 por accion',l,'exceso %.1f %%'%(100*(c/l-1)))
print('total',tot)
