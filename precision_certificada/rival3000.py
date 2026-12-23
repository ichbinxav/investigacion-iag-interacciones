# Exploratorio, decidido despues de ver los 100 casos: la regla sencilla (2 o 3 bits en todo y repasar las k mejores) en 3.000 estados distintos
import os,sys,json,time,numpy as np,torch
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/wl28_salida'); os.chdir(R+'/wl28_salida'); import archivo2 as A
V,N,g,n,D=152064,3584,256,3000,'mps'; t0=time.time(); torch.manual_seed(77); H=np.load('examen_estados.npy',mmap_mode='r'); ix=np.linspace(37,len(H)-41,n).astype(int); h=torch.from_numpy(np.array(H[ix]).astype('f4')).to(D)
P=torch.from_numpy(np.load(os.environ['DIRS'])[:,:64].copy()).to(D); hr=h-(h@P)@P.T; hr=hr-(hr@P)@P.T; a=h@P; u=torch.rand(N,device=D)-.5; uh=(u*hr).view(n,-1,g).sum(2); nb2=(hr.view(n,-1,g)**2).sum(2)
M=A.Lector('mix_337.bin'); hoef=float(np.sqrt(np.log(2*V*5/1e-3)/2)); T={b:None for b in(2,3,'ref')}; viol={2:0,3:0}
def junta(o,y,q):
    v,i=y.topk(64,0); i=i+q; 
    if o is None: return v,i
    v=torch.cat([o[0],v]); i=torch.cat([o[1],i]); w,j=v.topk(64,0); return w,i.gather(0,j)
for q in range(0,V,4096):
    e=min(V,q+4096); W=torch.from_numpy(M.filas(q,e)).to(D); m=e-q; ex=(W@P)@a.T; y0=W@hr.T+ex; T['ref']=junta(T['ref'],y0,q); B=W.view(m,-1,g); esc=B.abs().amax(2)*1.0001+1e-12; gr=esc/2; lo=-esc-gr/2; w1=B+u.view(1,-1,g)*gr[:,:,None]
    for b in(2,3):
        p=gr/2**(b-2); y=((lo[:,:,None]+(torch.floor((w1-lo[:,:,None])/p[:,:,None])+.5)*p[:,:,None]).view(m,N)@hr.T)-(gr@uh.T)+ex; viol[b]+=int(((y-y0).abs()>hoef*torch.sqrt((p**2)@nb2.T)+2e-3).sum()); T[b]=junta(T[b],y,q)
top=T['ref'][1][0]; r=dict(n=n,violaciones=viol,pares=n*V)
for b in(2,3): r['%d bits'%b]={('repaso %d'%k):int((T[b][1][:k]==top).any(0).sum()) for k in(1,4,16,64)}
r['s']=round(time.time()-t0); print(json.dumps(r)); open(R+'/precision_certificada/rival3000.json','w').write(json.dumps(r))
