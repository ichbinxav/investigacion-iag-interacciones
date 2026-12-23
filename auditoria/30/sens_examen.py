"""Auditoria 30. Sensibilidad PREVISTA de cada fila en los once grupos del examen, sin los pesos originales: p(1-p) * varianza del error Q4_K. El perfil del error por columna (error^2 / paso^2) se mide en las filas protegidas, volviendo a pasar a Q4_K su version Q6_K. Suponer paso^2/12 en todas las columnas daba 7 veces de mas.
uso: sens_examen.py tmp    (necesita examen4.npz de sesgo.py; reanudable)"""
import sys,os,time,types,numpy as np,torch
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/wl28_salida'; sys.path.insert(0,R); ar=types.ModuleType('archivo'); ar.V,ar.N=152064,3584; sys.modules['archivo']=ar
import archivo2 as A; from formatos import qk
T=sys.argv[1]; D='mps'; V,N,C=152064,3584,4096; t0=time.time(); B=dict(np.load(T+'/examen4.npz')); lz=np.logaddexp(B['lP'],B['lU'])[::4]; ix=B['ix'][::4]; E=np.load(R+'/resultados3.npz'); L=np.repeat(E['idioma'],16); G=['en','es','zh','ko','ar','hi','fr','de','ja','ru','codigo']
h=torch.from_numpy(np.array(np.load(R+'/examen_estados.npy',mmap_mode='r')[ix])).to(D).float(); Z=torch.from_numpy(lz.astype('f')).to(D); gi=[torch.from_numpy(np.flatnonzero(L==l)).to(D) for l in G]; im=torch.from_numpy(np.load(R+'/seleccion3.npz')['im']).to(D)
f=T+'/sens.npz'; X=dict(np.load(f)) if os.path.exists(f) else dict(s=np.zeros((11,V),'f8'),pm=np.zeros((11,V),'f8'),hecho=np.zeros(38,bool)); M=A.Lector(R+'/mix_337.bin'); num=torch.zeros(N,device=D); nf=0
for a in range(0,V,16384):   # perfil por columna, con 1 de cada 4 trozos
    r=np.flatnonzero(M.m[a:a+4096]); w=torch.from_numpy(M.filas(a,min(V,a+4096))[r]).to(D); r4,(ls,_,d,_,_)=qk(w,4,im,True); st2=((d*ls)**2).reshape(len(r),112).repeat_interleave(32,1); num+=((r4-w)**2/st2.clamp(min=1e-20)).clamp(max=1).sum(0); nf+=len(r)
v=num/nf; hv=(h.pow(2)*v).view(len(h),112,32).sum(2); print('perfil: media %.4f (1/12 = 0.0833), ponderada por la energia de los estados %.4f'%(v.mean().item(),((h.pow(2).mean(0)*v).sum()/h.pow(2).mean(0).sum()).item()),'filas',nf)
for c in range(38):
    if X['hecho'][c]: continue
    a,e=c*C,min(V,c*C+C); w=torch.from_numpy(M.filas(a,e)).to(D); _,(ls,lm,d,dm,_)=qk(w,4,im,True); va=((d*ls)**2).reshape(e-a,112)
    p=torch.exp(h@w.T-Z[:,None]); q=p*(1-p)*(hv@va.T)
    for j,g in enumerate(gi): X['s'][j,a:e]=q[g].mean(0).cpu().numpy(); X['pm'][j,a:e]=p[g].mean(0).cpu().numpy()
    X['hecho'][c]=1
    if time.time()-t0>27: break
np.savez(f,**X); print(int(X['hecho'].sum()),'de 38','%.0fs'%(time.time()-t0))
