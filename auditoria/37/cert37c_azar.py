"""Auditoria 37: cert37b.py eligiendo al azar segun las probabilidades (temperatura 1): se suma ruido de Gumbel fijado de antemano y se certifica el maximo de la suma.
Eleccion de m con 200 estados de calib_estados.npy; examen con los 3.000 estados de rival3000.py, que no son de ese archivo.
uso: cert37b.py paso1|paso2 TMP elige|examen a b M,M,..  |  cierra TMP elige|examen M,M,..   (M = lista de m)"""
import sys,os,json,time,numpy as np,torch
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S=R+'/wl28_salida'; sys.path.insert(0,S)
modo,TMP,cor=sys.argv[1:4]; ms=[int(x) for x in sys.argv[-1].split(',')]; V,N,g,K,D=152064,3584,256,64,'mps'; L=6; DEL=1e-3; Mn=len(ms); TR=[0,40960,81920,122880]
H=np.load(S+('/calib_estados.npy' if cor=='elige' else '/examen_estados.npy'),mmap_mode='r').reshape(-1,N); n=200 if cor=='elige' else 300; ix=np.linspace(37,len(H)-41,n).astype(int); fn=lambda p,a:f'{TMP}/b_{cor}_{p}_{a}.npz'
if modo!='cierra':
    import archivo2 as A
    torch.manual_seed(5 if cor=='elige' else 371); h=torch.from_numpy(np.array(H[ix]).astype('f4')).to(D); P=torch.from_numpy(np.load(TMP+'/U64.npy')).to(D)
    hr=h-(h@P)@P.T; hr=hr-(hr@P)@P.T; a=h@P; nb2=(hr.view(n,-1,g)**2).sum(2); u=torch.rand(N,device=D)-.5; uh=(u*hr).view(n,-1,g).sum(2); kk=float(np.sqrt(2*np.log((V+1)*L/DEL)/12)); M=A.Lector(S+'/mix_337.bin'); a0=int(sys.argv[4]); b0=min(V,int(sys.argv[5])); t0=time.time()
    if modo=='paso1': bajo=np.full((Mn,L,n),-1e9); mref=np.full(n,-1e9); top=np.zeros(n,int); riv=np.zeros(n); viol=np.zeros((Mn,L),'i8')
    else:
        ps=[np.load(fn('p1',q)) for q in TR]; bl=np.max([x['bajo'] for x in ps],0); j=np.argmax([x['mref'] for x in ps],0); top=np.array([ps[j[i]]['top'][i] for i in range(n)]); sr=torch.tensor([ps[j[i]]['riv'][i] for i in range(n)],dtype=torch.float32,device=D); cnt=np.zeros((Mn,L,n),'i8'); gan=np.zeros((Mn,L,n),bool); ran=np.zeros(n,'i8')
    for q in range(a0,b0,2048):
        e=min(b0,q+2048); m=e-q; W=torch.from_numpy(M.filas(q,e)).to(D); c=W@P; c16=c.half().float(); ex16=c16@a.T; r16=(c16.abs()*2**-11+2**-25)@a.abs().T; torch.manual_seed(1000+q); G=-torch.log(-torch.log(torch.rand(m,n,device=D).clamp(1e-9,1-6e-8))); ref=W@hr.T+c@a.T+G; ex16=ex16+G; B=W.view(m,-1,g); esc=B.abs().amax(2)*1.0001+1e-12
        mej=None
        for t in(.25,.32,.4,.5,.62,.8):
            d=(esc*t*1.3)[:,:,None]; r=torch.clamp(torch.round(B/d),-1,1)*d; E=((r-B)**2).sum(2)
            if mej is None: mej,Er=r.clone(),E
            else: jj=E<Er; mej=torch.where(jj[:,:,None],r,mej); Er=torch.minimum(E,Er)
        y3=mej.view(m,N)@hr.T+ex16
        if modo=='paso1': v,i=ref.max(0); v,i=v.cpu().numpy(),i.cpu().numpy(); w=v>mref; mref=np.where(w,v,mref); top=np.where(w,i+q,top); riv=np.where(w,y3.cpu().numpy()[i,np.arange(n)],riv)
        else: ran+=(y3>sr).sum(0).cpu().numpy(); t=np.flatnonzero((top>=q)&(top<e))
        for z,mm in enumerate(ms):
            gr=2*esc/mm; lo=-esc-gr/2; w1=B+u.view(1,-1,g)*gr[:,:,None]; viv=torch.ones_like(ref,dtype=torch.bool)
            for k in range(L):
                p=gr/2**k; y=(lo[:,:,None]+(torch.floor((w1-lo[:,:,None])/p[:,:,None])+.5)*p[:,:,None]).view(m,N)@hr.T-gr@uh.T+ex16; r=kk*torch.sqrt((p**2)@nb2.T)+2e-3+r16
                if modo=='paso1': bajo[z,k]=np.maximum(bajo[z,k],(y-r).amax(0).cpu().numpy()); viol[z,k]+=int(((y-ref).abs()>r).sum())
                else: viv&=(y+r)>=torch.from_numpy(bl[z,k].astype('f4')).to(D); cnt[z,k]+=viv.sum(0).cpu().numpy(); gan[z,k,t]=viv[torch.from_numpy(top[t]-q).to(D),torch.from_numpy(t).to(D)].cpu().numpy()
    np.savez(fn('p1',a0),bajo=bajo,mref=mref,top=top,riv=riv,viol=viol) if modo=='paso1' else np.savez(fn('p2',a0),cnt=cnt,gan=gan,ran=ran); print(cor,modo,a0,round(time.time()-t0,1),'s',flush=True)
else:
    p1=[np.load(fn('p1',q)) for q in TR]; p2=[np.load(fn('p2',q)) for q in TR]; cnt=sum(x['cnt'] for x in p2); gan=np.any([x['gan'] for x in p2],0); ran=sum(x['ran'] for x in p2); fijo=K*16/N+16/g; Q=dict(n=n); tx=ix//(256 if cor!='elige' else 1); u_,gt=np.unique(tx,return_inverse=True); rr=np.random.default_rng(3).integers(0,len(u_),(5000,len(u_)))
    for z,mm in enumerate(ms):
        bits=np.zeros(n); mal=a16=0
        for i in range(n):
            t=V*(np.log2(mm+1)+fijo)
            for k in range(L):
                c=cnt[z,k,i]
                if c==1 or k==L-1: break
                t+=c
            if c>1: t+=16*c; a16+=1
            mal+=not gan[z,k,i]; bits[i]=t/V
        s=np.bincount(gt,bits); q=np.bincount(gt); bo=s[rr].sum(1)/q[rr].sum(1)
        Q[f'm{mm}']=dict(bits=round(bits.mean(),3),ic_por_texto=[round(float(v),3) for v in np.quantile(bo,[.025,.975])],p90=round(float(np.quantile(bits,.9)),3),mal=int(mal),a16=a16,violaciones=int(sum(x['viol'][z].sum() for x in p1)),quedan_media=cnt[z].mean(1).round(1).tolist())
    Q['r3niv']={f'repaso{k}':dict(aciertos=int((ran<k).sum()),bits=round(float(np.log2(3))+fijo+16*k/V,3)) for k in(1,4,16,64,256)}; Q['r3niv']['peor_puesto']=int(ran.max())+1; Q['textos']=len(u_)
    print(json.dumps(Q,indent=1)); json.dump(Q,open(os.path.dirname(os.path.abspath(__file__))+f'/cert37b_{cor}.json','w'),indent=1)
