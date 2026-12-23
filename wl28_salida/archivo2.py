"""WL28 v2: archivo real de la capa de salida. Cada fila son 14 bloques estandar de 256 pesos, Q4_K (144 B) o Q6_K (210 B).
Cabecera 32 B: 'WL28K46\\0', u32 filas, u32 ancho, u32 filas Q6_K, u32 0, 8 ceros | 19.008 B: un bit por fila, el menos significativo primero (1 = Q6_K) | filas en orden.
Q4_K, mismo orden que block_q4_K de ggml: d f16, dmin f16, 12 B con 8 escalas y 8 minimos de 6 bits, 128 B de codigos (x[i] | x[i+32]<<4 en grupos de 64). valor = d*esc*q - dmin*min
Q6_K: 128 B parte baja (x[i] | x[i+64]<<4), 64 B parte alta (4 x 2 bits), 16 escalas i8, d f16. valor = d*esc*(q-32)"""
import struct,numpy as np,torch
from archivo import V,N
MAGIA=b'WL28K46\0'; B4,B6=2016,2940; CAB=32+V//8
tam=lambda K:CAB+(V-K)*B4+K*B6
desplaz=lambda m:CAB+np.r_[0,np.where(m,B6,B4).cumsum()[:-1]]
def pon4(ls,lm,ds,dm,L):
    n=len(ls)//14; ls,lm=(t.reshape(-1,8).cpu().numpy().astype('u1') for t in(ls,lm)); L=L.reshape(-1,256).cpu().numpy().astype('u1').reshape(-1,4,64); o=np.zeros((len(ls),144),'u1')
    o[:,4:8]=ls[:,:4]|((ls[:,4:]>>4)<<6); o[:,8:12]=lm[:,:4]|((lm[:,4:]>>4)<<6); o[:,12:16]=(ls[:,4:]&15)|((lm[:,4:]&15)<<4)
    o[:,0:2]=ds.reshape(-1).half().cpu().numpy().astype('<f2').view('u1').reshape(-1,2); o[:,2:4]=dm.reshape(-1).half().cpu().numpy().astype('<f2').view('u1').reshape(-1,2); o[:,16:]=(L[:,:,:32]|(L[:,:,32:]<<4)).reshape(-1,128); return o.reshape(n,B4)
def saca4(u):
    u=u.reshape(-1,144); k,u=u[:,:4],u[:,4:]; ls=np.concatenate([u[:,:4]&63,(u[:,8:12]&15)|((u[:,:4]>>6)<<4)],1); lm=np.concatenate([u[:,4:8]&63,(u[:,8:12]>>4)|((u[:,4:8]>>6)<<4)],1); d=k.copy().view('<f2').astype('f'); q=u[:,12:].reshape(-1,4,32); L=np.concatenate([q&15,q>>4],2).reshape(-1,8,32).astype('f')
    return (L*(d[:,:1]*ls)[:,:,None]-(d[:,1:]*lm)[:,:,None]).astype('f').reshape(-1,N)
def pon6(l,d,L):
    n=len(l)//14; L=(L.reshape(-1,256).cpu().numpy()+32).astype('u1').reshape(-1,2,128); o=np.zeros((len(l),210),'u1'); a,h=L&15,L>>4
    o[:,:128]=(a[:,:,:64]|(a[:,:,64:]<<4)).reshape(-1,128); h=h.reshape(-1,2,4,32); o[:,128:192]=(h[:,:,0]|(h[:,:,1]<<2)|(h[:,:,2]<<4)|(h[:,:,3]<<6)).reshape(-1,64); o[:,192:208]=l.reshape(-1,16).cpu().numpy().astype('i1').view('u1'); o[:,208:]=d.reshape(-1).half().cpu().numpy().astype('<f2').view('u1').reshape(-1,2); return o.reshape(n,B6)
def saca6(u):
    u=u.reshape(-1,210); b=u[:,:128].reshape(-1,2,64); a=np.concatenate([b&15,b>>4],2); c=u[:,128:192].reshape(-1,2,32); h=np.concatenate([(c>>k)&3 for k in(0,2,4,6)],2); L=(a|(h<<4)).reshape(-1,16,16).astype('f')-32
    return (L*(u[:,208:].copy().view('<f2').astype('f')*u[:,192:208].copy().view('i1'))[:,:,None]).astype('f').reshape(-1,N)
class Escritor:
    def __init__(s,ruta,m): s.m=m; s.o=desplaz(m); s.d=np.memmap(ruta,'u1','w+',shape=(tam(int(m.sum())),)); s.d[:32]=np.frombuffer(MAGIA+struct.pack('<4I',V,N,int(m.sum()),0)+bytes(8),'u1'); s.d[32:CAB]=np.packbits(m,bitorder='little')
    def pon(s,a,f4,f6):
        for m,f in((False,f4),(True,f6)):
            r=np.flatnonzero(s.m[a:a+len(f4)]==m)
            if len(r): s.d[s.o[a+r][:,None]+np.arange(f.shape[1])]=f[r]
class Lector:
    def __init__(s,ruta):
        s.d=np.memmap(ruta,'u1','r'); v,n,K,_=struct.unpack('<4I',s.d[8:24].tobytes()); assert s.d[:8].tobytes()==MAGIA and (v,n)==(V,N); s.m=np.unpackbits(np.asarray(s.d[32:CAB]),bitorder='little').astype(bool); assert s.m.sum()==K and len(s.d)==tam(K); s.o=desplaz(s.m)
    def filas(s,a,b):
        w=np.empty((b-a,N),'f')
        for m,t,f in((False,B4,saca4),(True,B6,saca6)):
            r=np.flatnonzero(s.m[a:b]==m)
            if len(r): w[r]=f(np.asarray(s.d[s.o[a+r][:,None]+np.arange(t)]))
        return w
