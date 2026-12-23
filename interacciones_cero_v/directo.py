from ventanas import H,ocultar
import sys,json,numpy as np
from pathlib import Path
src=Path(sys.argv[1]);sys.path.insert(0,str(src))
from minimo import classify
def pendientes(n,s,q):
    return [h for h in H if classify(n,s,q,h)==2]
def consulta(n,s,q,left,read,mode,threshold=None):
    seen={-1:s/n if left is None else left,n:s/n}
    todo=list(range(n));opened={};output={}
    while True:
        targets=[h for h in pendientes(len(todo),s,q) if threshold is None or h==threshold]
        if not targets:break
        h=targets[0]
        if mode=="cercano": h=min(targets,key=lambda t:abs(s-len(todo)*t))
        if mode=="residual": seen[n]=s/len(todo)
        if mode=="reflejo": seen[n]=2*s/len(todo)-seen[-1]
        if mode=="central": h=max(targets,key=lambda t:abs(s-len(todo)*t))
        sign=1 if s<len(todo)*h else -1
        def score(i):
            a=max(k for k in seen if k<i);b=min(k for k in seen if k>i)
            return sign*((b-i)*seen[a]+(i-a)*seen[b])/(b-a)
        i=max(todo,key=score);v=read(i)
        seen[i]=opened[i]=v;s-=v;q-=v*v;todo.remove(i)
    for h in H if threshold is None else (threshold,):
        side=classify(len(todo),s,q,h)
        output[h]=[int(opened[i]>=h) if i in opened else side for i in range(n)]
    return output,set(opened),seen[n-1] if n-1 in seen else s/len(todo)
z=np.load(src/'certificado.npz')
x=np.load(src/'potencia.npy')
ok=np.ones(int(z['size']),bool);ok[z['gaps']]=False
assert np.array_equal(ok,x>=0)
w=int(z['w']);hist={h:None for h in (*H,None)}
raw=list(zip(*(z[k].tolist() for k in ('n','s','q'))))
modes=['IV','cercano','residual','reflejo','central']
prev=dict.fromkeys(modes);result=[]
for subset in np.array_split(np.arange(len(raw)),2):
    counts=dict.fromkeys(modes,0)
    for j in subset:
        n,s,q=raw[j]
        if not n:prev=dict.fromkeys(modes);continue
        if not pendientes(n,s,q):
            prev=dict.fromkeys(modes,s/n);continue
        idx=j*w+np.flatnonzero(ok[j*w:(j+1)*w])
        floor=n-len(ocultar(x[idx].tolist(),H))
        for mode in modes:
            out,opened,prev[mode]=consulta(n,s,q,prev[mode],lambda i:int(x[idx[i]]),mode)
            assert len(opened)>=floor
            counts[mode]+=len(opened)
            for t,ans in out.items():assert np.array_equal(ans,x[idx]>=t)
    result.append(counts)
print(result);Path('directo.json').write_text(json.dumps(result,indent=2)+'\n')
