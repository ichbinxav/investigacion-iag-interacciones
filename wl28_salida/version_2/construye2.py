"""Construye los archivos WL28 v2. uso: construye2.py nombre=filas_Q6 ...   (calibracion: 15 textos por idioma, los mismos que en desarrollo2)"""
import sys,os,json,hashlib,numpy as np,torch
c=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,c); from archivo import salida,V,N; from formatos import *; import archivo2 as A
H=np.load(c+'/calib_estados.npy',mmap_mode='r'); lang=np.array(json.load(open(c+'/calib.json'))['idioma']); tok=np.load(c+'/calib.npy'); LG=['en','es','zh','ko','ar','hi']; pos=np.arange(0,512,2); torch.set_num_threads(4)
nd=np.concatenate([np.arange((lang==l).sum()) for l in LG]); cal=nd<15; im=torch.stack([torch.from_numpy(np.asarray(H[(np.flatnonzero(cal&(lang==l))[:,None]*512+pos).ravel()]).astype('f')).pow(2).mean(0) for l in LG]).mean(0); s=np.load(c+'/sensibilidad2.npz')['im'].mean(0); M={}
for z in sys.argv[1:]: k,K=z.split('='); m=np.zeros(V,bool); m[np.argsort(-s,kind='stable')[:int(K)]]=1; M[k]=m
np.savez_compressed(c+'/seleccion2.npz',im=im.numpy(),vistas=np.bincount(tok[cal].ravel(),minlength=V)>0,**M); E={k:A.Escritor(f'{c}/{k}.bin',m) for k,m in M.items()}
for a,w in salida():
    x=torch.from_numpy(w.astype('f')); w4,p4=qk(x,4,im,True); w6,p6=q6(x,im,True); f4,f6=A.pon4(*p4),A.pon6(*p6)
    if a%32768==0: assert np.array_equal(A.saca4(f4),w4.numpy()) and np.array_equal(A.saca6(f6),w6.numpy())
    for e in E.values(): e.pon(a,f4,f6)
for k,e in E.items(): e.d.flush(); d=open(f'{c}/{k}.bin','rb').read(); print(hashlib.sha256(d).hexdigest(),len(d),k+'.bin')
