"""Igual que wl27_en_examen28.py, pero guarda por separado la suma de las filas de 8 y de 4 bits. WL27 sobre los estados del examen de WL28. No carga ningun modelo: solo la matriz de salida, por trozos.
uso: wl27_en_examen28.py estados.npy tokens.npy(N,513) paso_posiciones estado_parcial.npz ZIP SEGUNDOS   (se repite hasta que diga FIN)"""
import sys,os,time,zipfile,hashlib,numpy as np,torch
t0=time.time(); ef,tf,k,pf,zp,lim=sys.argv[1:7]; k=int(k); torch.set_num_threads(1)
tok=np.load(tf); H=np.load(ef,mmap_mode='r'); Q=len(H)//len(tok); full=tok.shape[1]-1; pos=np.arange(0,full,full//Q); assert len(pos)==Q
sel=np.arange(k//2,Q,k); ii=(np.arange(len(tok))[:,None]*Q+sel).ravel(); y=tok[:,1+pos[sel]].ravel()
if os.path.exists(pf): z=np.load(pf); a0=int(z['a']); L8,L4,TG=(torch.from_numpy(z[c]) for c in('L8','L4','TG'))
else: a0=0; L8=torch.full((len(ii),),-float('inf')); L4=L8.clone(); TG=torch.zeros(len(ii))
raw=np.frombuffer(zipfile.ZipFile(zp).open('WL27_Qwen_GPTQ_Head.bin').read(),'u1')
if a0==0: assert hashlib.sha256(raw).hexdigest()=='7e620b037cd9841cc691591e6e6c3785eecefc73c6b6059e83782905944e5292'
bl=raw[16:].reshape(-1,154120); hi=np.unpackbits(bl[:,:8],axis=1,bitorder='little').astype(bool); sz=np.where(hi,3640,1848); off=(24+np.arange(2376)[:,None]*154120+np.c_[np.zeros(2376,int),sz.cumsum(1)[:,:-1]]).ravel(); hi=hi.ravel()
h=torch.from_numpy(np.ascontiguousarray(H[ii]).astype('f')); yt=torch.from_numpy(y.astype('i8')); a=a0
while a<152064 and time.time()-t0<float(lim):
    b=min(a+4096,152064); w=np.empty((b-a,3584),'f')
    for v,n in((True,3584),(False,1792)):
        r=np.flatnonzero(hi[a:b]==v); o=off[a:b][r][:,None]; s=raw[o+np.arange(56)].copy().view('<f2').astype('f'); c=raw[o+56+np.arange(n)]
        if not v: c=np.stack([c&15,c>>4],2).reshape(len(r),3584)
        w[r]=((c.reshape(len(r),28,128)-np.float32(127.5 if v else 7.5))*s[:,:,None]).reshape(len(r),3584)
    u=h@torch.from_numpy(w).T; M8=torch.from_numpy(hi[a:b]); L8=torch.logaddexp(L8,torch.logsumexp(u[:,M8],1)); L4=torch.logaddexp(L4,torch.logsumexp(u[:,~M8],1)); q=torch.nonzero((yt>=a)&(yt<b)).ravel(); TG[q]=u[q,yt[q]-a]; a=b
np.savez(pf,a=a,L8=L8.numpy(),L4=L4.numpy(),TG=TG.numpy(),ii=ii,sel=sel,y=y,t4=~hi[y])
print('FIN' if a==152064 else 'sigue',a,round(time.time()-t0,1),'s')
