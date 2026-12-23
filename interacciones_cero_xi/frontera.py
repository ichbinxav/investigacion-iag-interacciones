"""Diagnóstico en prefijos distintos de los de generación de IX. No es el filtro en línea."""
from init import *
from motor import Index
ix=Index(W,u)
m=W.mean(0,dtype='d')
axis=u.astype('d');axis/=np.linalg.norm(axis)
a=(W.astype('d')-m)@axis
rho=np.linalg.norm(W.astype('d')-m-a[:,None]*axis,axis=1)
res={}
for f in ['fresh','audit']:
    data=np.load(iv/(f+'.npy')); readings=np.zeros(3,'i8')
    forced=total=0
    for seq in data:
        for i,j in enumerate(seq[64:80]):x=red.step(j,i)
        y=ix.ask(x);ref=ix.ask(x,True)
        assert np.array_equal(y[:3],ref[:3]);readings+=y[3:]
        v=x.astype('d')
        t=W[ref[2]].astype('d')@v
        h=axis@v
        possible=(m@v+a*h+rho*np.linalg.norm(v-h*axis)>t+1e-6)
        possible[ref[:3]]=False
        forced+=int(possible.sum());total+=len(W)-3
    res[f]=dict(n=len(data),nonwinners=total,shell_forced=forced,counts=readings.tolist())
print(res);(base/'frontera.json').write_text(json.dumps(res,indent=2))
