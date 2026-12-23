"""Auditoria 37: repite el certificado B y prueba tres cambios. Va por tramos de filas para no pasar de 40 s.
uso: cert37.py dirs TMP | paso1 TMP CORRIDA a b | paso2 TMP CORRIDA a b | cierra TMP CORRIDA
CORRIDA: orig (los 100 estados y la semilla de mide.py) | nueva (300 estados distintos, semilla 37)
Radios:
 B0  el de mide.py: Hoeffding, 2V sucesos por nivel, holgura fija 2e-3
 B1  igual, con la varianza real del redondeo: un uniforme de anchura p es estrictamente subgaussiano, E exp(tX)=senh(tp/2)/(tp/2)<=exp(t^2 p^2/24)
 B2  B1 con un solo lado por fila y uno mas para la ganadora (V+1 sucesos por nivel), coordenadas comunes de verdad en f16 y su error de redondeo dentro del radio
"""
import sys,os,json,time,numpy as np,torch
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S=R+'/wl28_salida'; sys.path.insert(0,S)
modo,TMP=sys.argv[1:3]; V,N,g,K,D=152064,3584,256,64,'mps'; NIV=[2,3,4,6,8]; L=len(NIV); DEL=1e-3
if modo=='dirs':
    C=np.load(S+'/calib_estados.npy',mmap_mode='r').reshape(-1,N); c=np.array(C[::max(1,len(C)//12000)]).astype('f4'); t=torch.from_numpy(c).to(D); G=(t.T@t).cpu().double().numpy()
    w,U=np.linalg.eigh(G); np.save(TMP+'/U64.npy',U[:,::-1][:,:K].astype('f4').copy()); print('energia fuera',1-w[::-1][:K].sum()/w.sum()); sys.exit()
cor=sys.argv[3]; H=np.load(S+'/examen_estados.npy',mmap_mode='r'); io=np.linspace(100,len(H)-100,100).astype(int)
ix=io if cor=='orig' else np.linspace(211,len(H)-307,300).astype(int); assert cor=='orig' or not set(ix)&set(io); n=len(ix)
f1=lambda a:f'{TMP}/{cor}_p1_{a}.npz'; f2=lambda a:f'{TMP}/{cor}_p2_{a}.npz'; MET=('B0','B1','B2'); RIV=('r2azar','r2fijo','r3niv')
if modo in('paso1','paso2'):
    import archivo2 as A
    torch.manual_seed(2026 if cor=='orig' else 37); h=torch.from_numpy(np.array(H[ix]).astype('f4')).to(D); P=torch.from_numpy(np.load(TMP+'/U64.npy')).to(D)
    hr=h-(h@P)@P.T; hr=hr-(hr@P)@P.T; a=h@P; nb2=(hr.view(n,-1,g)**2).sum(2); u=torch.rand(N,device=D)-.5; uh=(u*hr).view(n,-1,g).sum(2)
    k0=float(np.sqrt(np.log(2*V*L/DEL)/2)); k1=float(np.sqrt(2*np.log(2*V*L/DEL)/12)); k2=float(np.sqrt(2*np.log((V+1)*L/DEL)/12)); M=A.Lector(S+'/mix_337.bin')
    def tramo(q,e):
        W=torch.from_numpy(M.filas(q,e)).to(D); m=e-q; c=W@P; ex=c@a.T; c16=c.half().float(); ex16=c16@a.T; r16=(c16.abs()*2**-11+2**-25)@a.abs().T
        ref=W@hr.T+ex; B=W.view(m,-1,g); esc=B.abs().amax(2)*1.0001+1e-12; gr=esc/2; lo=-esc-gr/2; w1=B+u.view(1,-1,g)*gr[:,:,None]; o={}; al={}
        for k,b in enumerate(NIV):
            p=gr/2**(b-2); rec=(lo[:,:,None]+(torch.floor((w1-lo[:,:,None])/p[:,:,None])+.5)*p[:,:,None]).view(m,N); y=rec@hr.T-gr@uh.T; s=torch.sqrt((p**2)@nb2.T)
            o['B0',k]=(y+ex,k0*s+2e-3); o['B1',k]=(y+ex,k1*s+2e-3); o['B2',k]=(y+ex16,k2*s+2e-3+r16)
            z=((y+ex-ref)/(s/12**.5)); al[k]=(z.pow(2).sum().item(),(z.abs()>3).sum().item(),(z.abs()>4).sum().item(),z.abs().max().item())
            if k==0: al['r2azar']=y+ex
        for nom in('r2fijo','r3niv'):
            mej=None
            for t in(.25,.32,.4,.5,.62,.8):
                d=esc*t if nom=='r2fijo' else esc*t*1.3; d=d[:,:,None]; r=(torch.clamp(torch.floor(B/d),-2,1)+.5)*d if nom=='r2fijo' else torch.clamp(torch.round(B/d),-1,1)*d; E=((r-B)**2).sum(2)
                if mej is None: mej,Er=r.clone(),E
                else: j=E<Er; mej=torch.where(j[:,:,None],r,mej); Er=torch.minimum(E,Er)
            al[nom]=mej.view(m,N)@hr.T+ex16
        return ref,(W@h.T),o,al,(ex16-ex).abs()
    a0,b0=int(sys.argv[4]),min(V,int(sys.argv[5])); t0=time.time(); X=None; F=(lambda q:np.load(q,allow_pickle=True))
    if modo=='paso2':
        ps=[F(f1(q)) for q in json.load(open(f'{TMP}/{cor}_tramos.json'))]; bl=np.max([x['bajo'] for x in ps],0); j=np.argmax([x['mref'] for x in ps],0); top=np.array([ps[j[i]]['top'][i] for i in range(n)]); sr=np.stack([ps[j[i]]['riv'][:,i] for i in range(n)],1); cnt=np.zeros((3,L,n),'i8'); gan=np.zeros((3,L,n),bool); ran=np.zeros((3,n),'i8')
    else: bajo=np.full((3,L,n),-1e9); mref=np.full(n,-1e9); top=np.zeros(n,int); riv=np.zeros((3,n)); viol=np.zeros((3,L),'i8'); Z=np.zeros((L,4)); mdir=np.full(n,-1e9); tdir=np.zeros(n,int); e16=[0.,0]
    for q in range(a0,b0,2048):
        e=min(b0,q+2048); ref,dr,o,al,d16=tramo(q,e)
        if modo=='paso1':
            v,i=ref.max(0); v,i=v.cpu().numpy(),i.cpu().numpy(); w=v>mref; mref=np.where(w,v,mref); top=np.where(w,i+q,top); v2,i2=dr.max(0); v2,i2=v2.cpu().numpy(),i2.cpu().numpy(); w2=v2>mdir; mdir=np.where(w2,v2,mdir); tdir=np.where(w2,i2+q,tdir)
            for z,r in enumerate(RIV): riv[z]=np.where(w,al[r].cpu().numpy()[i,np.arange(n)],riv[z])
            for z,mm in enumerate(MET):
                for k in range(L): y,r=o[mm,k]; bajo[z,k]=np.maximum(bajo[z,k],(y-r).amax(0).cpu().numpy()); viol[z,k]+=int(((y-ref).abs()>r).sum())
            for k in range(L): Z[k,:3]+=al[k][:3]; Z[k,3]=max(Z[k,3],al[k][3])
            e16[0]=max(e16[0],d16.max().item()); e16[1]+=int((d16>2e-3).sum())
        else:
            for z,mm in enumerate(MET):
                viv=torch.ones_like(ref,dtype=torch.bool)
                for k in range(L):
                    y,r=o[mm,k]; viv&=(y+r)>=torch.from_numpy(bl[z,k].astype('f4')).to(D); cnt[z,k]+=viv.sum(0).cpu().numpy(); vv=viv.cpu().numpy(); t=np.flatnonzero((top>=q)&(top<e)); gan[z,k,t]=vv[top[t]-q,t]
            for z,r in enumerate(RIV): ran[z]+=(al[r]>torch.from_numpy(sr[z].astype('f4')).to(D)).sum(0).cpu().numpy()
    if modo=='paso1': np.savez(f1(a0),bajo=bajo,mref=mref,top=top,riv=riv,viol=viol,Z=Z,mdir=mdir,tdir=tdir,e16=e16)
    else: np.savez(f2(a0),cnt=cnt,gan=gan,ran=ran)
    print(cor,modo,a0,b0,round(time.time()-t0,1),'s')
else:
    tr=json.load(open(f'{TMP}/{cor}_tramos.json')); p1=[np.load(f1(q)) for q in tr]; p2=[np.load(f2(q)) for q in tr]; cnt=sum(x['cnt'] for x in p2); gan=np.any([x['gan'] for x in p2],0); ran=sum(x['ran'] for x in p2); tot=n*V
    j=np.argmax([x['mref'] for x in p1],0); top=np.array([p1[j[i]]['top'][i] for i in range(n)]); jd=np.argmax([x['mdir'] for x in p1],0); td=np.array([p1[jd[i]]['tdir'][i] for i in range(n)])
    paso=[np.log2(2**b+2**(b-2)) for b in NIV]; extra=K*16/N; Q={'n':n,'pares':tot,'igual_a_Wh_directo':int((top==td).sum()),'violaciones':{m:sum(x['viol'][z] for x in p1).tolist() for z,m in enumerate(MET)}}
    Z=sum(x['Z'][:,:3] for x in p1)/tot; Q['error_normalizado']={NIV[k]:dict(desv=round(float(Z[k,0]**.5),3),mas3=float(Z[k,1]),mas4=float(Z[k,2]),max=round(float(max(x['Z'][k,3] for x in p1)),2)) for k in range(L)}
    Q['redondeo_f16_coordenadas']=dict(max=max(float(x['e16'][0]) for x in p1),fraccion_mayor_que_holgura=sum(float(x['e16'][1]) for x in p1)/tot); BT={}
    for z,m in enumerate(MET):
        bits=np.zeros(n); mal=0; a16=0
        for i in range(n):
            t=V*(paso[0]+extra+16/g)
            for k in range(L):
                c=cnt[z,k,i]
                if c==1 or k==L-1: break
                t+=c*(paso[k+1]-paso[k])
            if c>1: t+=16*c; a16+=1
            mal+=not gan[z,k,i]; bits[i]=t/V
        BT[m]=bits; Q[m]=dict(bits=round(bits.mean(),3),p90=round(float(np.quantile(bits,.9)),3),mal=int(mal),a16=a16,quedan_media=cnt[z].mean(1).round(1).tolist())
    r=np.random.default_rng(1).integers(0,n,(20000,n))
    for x,y in(('B1','B0'),('B2','B0')): d=(BT[x]-BT[y])[r].mean(1); Q[f'{x}-{y}']=[round(float(v),3) for v in((BT[x]-BT[y]).mean(),*np.quantile(d,[.025,.975]))]
    for z,(m,b) in enumerate(zip(RIV,(paso[0],2,np.log2(3)))): Q[m]={f'repaso{k}':dict(aciertos=int((ran[z]<k).sum()),bits=round(b+extra+16/g+16*k/V,3)) for k in(1,16,64,256,1024)}; Q[m]['peor_puesto']=int(ran[z].max())+1
    print(json.dumps(Q,indent=1)); json.dump(Q,open(os.path.dirname(os.path.abspath(__file__))+f'/cert37_{cor}.json','w'),indent=1)
