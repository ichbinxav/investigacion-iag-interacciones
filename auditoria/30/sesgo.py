"""Auditoria 30. Recorre mix_337.bin (solo lectura) y guarda, por posicion, lo necesario para corregir el sesgo contra las filas Q4_K.
uso: sesgo.py {examen|desarrollo} paso trozo_ini trozo_fin tmp    (reanudable: suma logaritmica por trozos)
Desarrollo = los 10 textos por idioma que WL28 uso para elegir. Examen = ya abierto: lo que salga aqui es exploratorio."""
import sys,os,json,time,numpy as np,torch
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/wl28_salida'; sys.path.insert(0,R)
import types; ar=types.ModuleType('archivo'); ar.V,ar.N=152064,3584; sys.modules['archivo']=ar   # archivo.py abre red solo si se llama a salida(); aqui ni se importa
import archivo2 as A
cual,paso,a0,a1,T=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; D='mps'; V,N,C=152064,3584,8192; t0=time.time()
if cual=='examen':
    H=np.load(R+'/examen_estados.npy',mmap_mode='r'); tok=np.load(R+'/examen.npy'); q=np.arange(0,256,paso); ix=(np.arange(len(tok))[:,None]*256+q).ravel(); y=tok[:,1+2*q].ravel()
else:
    H=np.load(R+'/calib_estados.npy',mmap_mode='r'); J=np.array(json.load(open(R+'/calib.json'))['idioma']); tok=np.load(R+'/calib.npy'); nd=np.concatenate([np.arange((J==l).sum()) for l in('en','es','zh','ko','ar','hi')]); d=np.flatnonzero(nd>=15); q=np.arange(0,256,paso); ix=(d[:,None]*512+2*q).ravel(); y=tok[d][:,1+2*q].ravel()
h=torch.from_numpy(np.array(H[ix])).to(D).float(); n=len(h); im=torch.from_numpy(np.load(R+'/seleccion3.npz')['im']).to(D); f=f'{T}/{cual}{paso}.npz'
K=['lP','lU','lUa']; X={k:np.full(n,-np.inf) for k in K}; X.update(zt=np.zeros(n),zta=np.zeros(n),alfa=np.ones(V),hecho=np.zeros(V//C+1,bool),y=y,ix=ix)
if os.path.exists(f): X=dict(np.load(f))
L=A.Lector(R+'/mix_337.bin')
for c in range(a0,a1):
    a,e=c*C,min(V,c*C+C)
    if a>=V or X['hecho'][c]: continue
    w=torch.from_numpy(L.filas(a,e)).to(D); u=torch.from_numpy(~L.m[a:e]).to(D)
    # paso de cada bloque de 32 en las filas Q4_K, y encogimiento esperado: 1 + error/energia, ponderados por la matriz de importancia
    r=np.flatnonzero(~L.m[a:e]); b=np.asarray(L.d[L.o[a+r][:,None]+np.arange(A.B4)]).reshape(-1,144); k=b[:,4:]; ls=np.concatenate([k[:,:4]&63,(k[:,8:12]&15)|((k[:,:4]>>6)<<4)],1); st=(b[:,:2].copy().view('<f2').astype('f')*ls).reshape(len(r),-1)
    al=torch.ones(e-a,device=D); ib=im.view(-1,32).sum(1); al[torch.from_numpy(r).to(D)]=1+(torch.from_numpy(st).to(D)**2/12*ib).sum(1)/(w[torch.from_numpy(r).to(D)]**2*im).sum(1).clamp(min=1e-12); X['alfa'][a:e]=al.cpu().numpy()
    s=np.flatnonzero((y>=a)&(y<e))
    for i in range(0,n,4096):
        z=h[i:i+4096]@w.T; o={'lP':z.masked_fill(u,-torch.inf),'lU':z.masked_fill(~u,-torch.inf),'lUa':(z*al).masked_fill(~u,-torch.inf)}
        for kk,v in o.items(): X[kk][i:i+4096]=np.logaddexp(X[kk][i:i+4096],torch.logsumexp(v,1).cpu().numpy())
        g=s[(s>=i)&(s<i+4096)]
        if len(g): v=z[torch.from_numpy(g-i).to(D),torch.from_numpy(y[g]-a).to(D)].cpu().numpy(); X['zt'][g]=v; X['zta'][g]=v*X['alfa'][y[g]]
    X['hecho'][c]=1; np.savez(f,**X)
    if time.time()-t0>28: break
print(cual,'hechos',int(X['hecho'].sum()),'de 19','%.0fs'%(time.time()-t0))
