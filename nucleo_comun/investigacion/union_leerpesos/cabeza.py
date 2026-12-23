import sys,os,json,time,numpy as np,torch
R=os.path.abspath('../../..'); Y=os.getcwd(); sys.path.insert(0,R+'/wl28_salida'); os.chdir(R+'/wl28_salida')
import archivo2 as A
t0=time.time(); K,n,V,N,g,D=64,40,152064,3584,256,'mps'; NIV=[2,3,4,6,8]; torch.manual_seed(2026)
C=np.load('calib_estados.npy',mmap_mode='r').reshape(-1,N); t=torch.from_numpy(np.array(C[::max(1,len(C)//6000)]).astype('f4')).to(D)
P=torch.from_numpy(np.linalg.eigh((t.T@t).cpu().double().numpy())[1][:,::-1][:,:K].astype('f4').copy()).to(D)
H=np.load('examen_estados.npy',mmap_mode='r').reshape(-1,N); ix=np.sort(np.random.default_rng(77).choice(len(H),n,False)); h=torch.from_numpy(np.array(H[ix]).astype('f4')).to(D)
hr=h-(h@P)@P.T; hr=hr-(hr@P)@P.T; a=h@P; nb=hr.view(n,-1,g).norm(dim=2); u=torch.rand(N,device=D)-.5; uh=(u*hr).view(n,-1,g).sum(2)
hoef=float(np.sqrt(np.log(2*V*5/1e-3)/2)); M=A.Lector('mix_337.bin'); s=torch.empty(5,n,V); r={c:torch.empty(5,n,V) for c in'AB'}; ref=torch.empty(n,V); viol=0
print('listo',time.time()-t0,flush=True)
for q in range(0,V,4096):
    e=min(V,q+4096); W=torch.from_numpy(M.filas(q,e)).to(D); m=e-q; ex=(W@P)@a.T; z=W@hr.T+ex; ref[:,q:e]=z.T.cpu()
    B=W.view(m,-1,g); esc=B.abs().amax(2)*1.0001+1e-12; gr=2*esc/4; lo=-esc-gr/2; w1=B+u.view(1,-1,g)*gr[:,:,None]
    for k,b in enumerate(NIV):
        p=gr/2**(b-2); rec=lo[:,:,None]+(torch.floor((w1-lo[:,:,None])/p[:,:,None])+.5)*p[:,:,None]
        y=rec.view(m,N)@hr.T-gr@uh.T+ex; ra=((w1-rec).norm(dim=2)*1.00001)@nb.T+2e-3; rb=hoef*torch.sqrt((p**2)@(nb**2).T)+2e-3
        d=(y-z).abs(); viol+=int((d>ra).sum())+int((d>rb).sum()); s[k,:,q:e]=y.T.cpu(); r['A'][k,:,q:e]=ra.T.cpu(); r['B'][k,:,q:e]=rb.T.cpu()
real=np.array([np.log2(2**b+2**(b-2)) for b in NIV]+[0]); real[5]=real[4]+16; top=ref.argmax(1); res=dict(n=n,violaciones=viol)
for c in'AB':
    tab=(16 if c=='B' else 56)/g+K*16/N; o=[];mn=[];mal=0
    for i in range(n):
        def coste(thr,quita):
            niv=torch.full((V,),5); 
            for k in range(4,-1,-1): niv[(s[k,i]+r[c][k,i])<thr]=k
            niv[quita]=5; return real[niv.numpy()].mean()+tab,niv
        S=s[0,i].topk(64).indices; x,niv=coste(ref[i,S].max(),S); L5=(niv==5).nonzero()[:,0]; mal+=int(L5[ref[i,L5].argmax()]!=top[i]); o.append(x)
        mn.append(coste(ref[i,top[i]],top[i:i+1])[0])
    res[c]=dict(centinelas=float(np.mean(o)),minimo_posible=float(np.mean(mn)),max=float(np.max(o)),mal=mal)
res['seg']=time.time()-t0; print(res); json.dump(res,open(Y+'/cabeza.json','w'))
