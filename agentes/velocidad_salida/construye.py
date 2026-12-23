"""Cuantiza a Q5_K y Q6_K (formatos.py, sin calibrar) los pesos descodificados de mix_337, los empaqueta en RAM compartida y calcula los logits de referencia.
Los pesos originales no estan en disco: estos Q5_K/Q6_K valen para tiempo y memoria, no para calidad."""
import sys,time,json,hashlib,numpy as np
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import torch; from comun import *; sys.path.insert(1,S28)
from formatos import qk,q6; import archivo2 as A
def pon5(ls,lm,ds,dm,L):   # block_q5_K de ggml: d,dmin f16 | 12 B escalas | 32 B bit alto | 128 B
    n=len(ls)//14; ls,lm=(t.reshape(-1,8).cpu().numpy().astype('u1') for t in(ls,lm)); L=L.reshape(-1,256).cpu().numpy().astype('u1').reshape(-1,4,64); o=np.zeros((len(ls),176),'u1')
    o[:,4:8]=ls[:,:4]|((ls[:,4:]>>4)<<6); o[:,8:12]=lm[:,:4]|((lm[:,4:]>>4)<<6); o[:,12:16]=(ls[:,4:]&15)|((lm[:,4:]&15)<<4)
    for k,d in((0,ds),(2,dm)): o[:,k:k+2]=d.reshape(-1).half().cpu().numpy().astype('<f2').view('u1').reshape(-1,2)
    a,b=L[:,:,:32],L[:,:,32:]; o[:,48:]=((a&15)|((b&15)<<4)).reshape(-1,128); h=np.zeros((len(ls),32),'u1')
    for g in range(4): h|=((a[:,g]>>4)<<(2*g))|((b[:,g]>>4)<<(2*g+1))
    o[:,16:48]=h; return o.reshape(n,B5)
def saca5(u):
    u=u.reshape(-1,176); k=u[:,4:16]; ls=np.concatenate([k[:,:4]&63,(k[:,8:]&15)|((k[:,:4]>>6)<<4)],1); lm=np.concatenate([k[:,4:8]&63,(k[:,8:]>>4)|((k[:,4:8]>>6)<<4)],1); d=u[:,:4].copy().view('<f2').astype('f'); q=u[:,48:].reshape(-1,4,32); h=u[:,16:48]
    a=np.stack([(q[:,g]&15)|(((h>>(2*g))&1)<<4) for g in range(4)],1); b=np.stack([(q[:,g]>>4)|(((h>>(2*g+1))&1)<<4) for g in range(4)],1); L=np.concatenate([a,b],2).reshape(-1,8,32).astype('f')
    return (L*(d[:,:1]*ls)[:,:,None]-(d[:,1:]*lm)[:,:,None]).astype('f').reshape(-1,N)
if __name__=='__main__':
    t0=time.time(); D='mps'; M=A.Lector(MIX); x=estados(); cpu=CPU(1); cpu.L.redondea(*[C.c_void_p(v.ctypes.data) if not isinstance(v,int) else v for v in(x,16,cpu.xi,cpu.sx,cpu.bs)]); xr=(cpu.xi.reshape(16,14,256)*cpu.sx[:,:,None]).reshape(16,N).astype('f8'); xd=x.astype('f8')
    s5,s6,sr=compartida('q5',NM['q5']),compartida('q6',NM['q6']),compartida('ref',2*3*16*V*4); q5=np.ndarray((V,B5),'u1',s5.buf); q6b=np.ndarray((V,B6),'u1',s6.buf); ref=np.ndarray((2,3,16,V),'f4',sr.buf)
    for a in range(0,V,2048):
        b=min(V,a+2048); w=M.filas(a,b); X=torch.from_numpy(w).to(D); r5,p5=qk(X,5,None,True); r6,p6=q6(X,None,True); q5[a:b]=pon5(*p5); q6b[a:b]=A.pon6(*p6); r5,r6=r5.cpu().numpy(),r6.cpu().numpy()
        assert np.array_equal(saca5(q5[a:b]),r5) and np.array_equal(A.saca6(q6b[a:b]),r6)   # el empaquetado devuelve los valores de formatos.py
        for j,W in enumerate((w,r5,r6)): W=W.astype('f8').T; ref[0,j,:,a:b]=xd@W; ref[1,j,:,a:b]=xr@W
        if a%32768==0: print('%4.0fs'%(time.time()-t0),b,flush=True)
    del M; h=lambda f:hashlib.sha256(f).hexdigest(); print(json.dumps(dict(q5=h(s5.buf),q6=h(s6.buf),referencia=h(sr.buf),mix=h(open(MIX,'rb').read()),segundos=round(time.time()-t0))),flush=True)
    import os; os._exit(0)
