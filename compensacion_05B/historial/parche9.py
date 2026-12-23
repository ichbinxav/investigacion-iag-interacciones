R='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/'
p=R+'lib/ligero.py';s=open(p).read()
def c(a,b):
 global s;assert s.count(a)==1,a;s=s.replace(a,b)
i=s.index('def embebe');j=s.index('def vocab');s=s[:i]+'''def embebe(p,ids):
 "Lista de lotes de 512 fichas, ya en la GPU"
 T,dt=_e(p.st);k=max(1,512//ids.shape[1]);return [torch.from_numpy(np.array(T[ids[j:j+k]])).view(dt).float().to(dev) for j in range(0,len(ids),k)]
'''+s[j:]
i=s.index('def lote');j=s.index('class Gram');s=s[:i]+'''def recorre(x,f):
 for j in range(len(x)):
  x[j]=f(x[j])
  if j%16==15:torch.mps.synchronize()
 torch.mps.synchronize()
'''+s[j:]
i=s.index('def nll');s=s[:i]+'''def nll(x,y,E,norma):
 "x: lista de lotes (B,T,D); y: (N,T). Perdida media por ventana."
 T=x[0].shape[1];q=torch.as_tensor(y).reshape(-1);n=[a.shape[0]*T for a in x];ini=np.cumsum([0]+n);H=[M.rms(a,norma).reshape(-1,M.D) for a in x]
 mx=[None]*len(H);t=[torch.zeros(k,device=dev) for k in n]
 for k,e in enumerate(E):
  e=e.float().T
  for i,h in enumerate(H):
   l=h@e;m=torch.logsumexp(l,1);mx[i]=m if mx[i] is None else torch.logaddexp(mx[i],m);z=q[ini[i]:ini[i+1]];s=((z//2374)==k).nonzero()[:,0]
   if len(s):t[i][s.to(dev)]=l[s.to(dev),(z[s]-k*2374).to(dev)]
  torch.mps.synchronize()
 return torch.cat([(a-b).cpu() for a,b in zip(mx,t)]).double().reshape(-1,T).mean(1).numpy()
'''
open(p,'w').write(s)
p=R+'brazo.py';s=open(p).read()
c("for j in range(NCAL):A.suma(entrada(x[j:j+1].to(dev)))","for y in x:A.suma(entrada(y))")
c("np.concatenate([G.nll(x[j:j+2].to(dev),ids[j:j+2,1:],E,n) for j in range(0,len(x),2)])","G.nll(x,ids[:,1:],E,n)")
open(p,'w').write(s)
