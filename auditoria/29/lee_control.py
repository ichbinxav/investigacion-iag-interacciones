"""Uso: lee_control.py RAIZ cal.npz t4.npz mcal.npz mex.npz"""
import sys,json,numpy as np
A=sys.argv[1]; wc,we,mc,me=(np.load(f) for f in sys.argv[2:6]); R=np.load(A+'/wl28_salida/resultados3.npz'); L=R['idioma']; gr=R['grupo']; pc=lambda x:100*np.expm1(x); D=['en','es','zh','ko','ar','hi']; K=np.linspace(-.6,.6,1201)
nll=lambda z,k:np.logaddexp(z['L8'],z['L4']+k)-z['TG']-k*z['t4']; print('control reproduce la perdida guardada de mix_337: diferencia maxima',np.abs(nll(me,0)-R['nll_mix_337'][:,me['sel']].ravel()).max())
J=json.load(open(A+'/wl27_prueba/nuevos.json')); C=np.repeat([J[i]['idioma'] for i in json.load(open(A+'/wl28_salida/calib.json'))['indices']],len(wc['sel'])); aj=lambda z:K[np.mean([[nll(z,k)[C==l].mean() for k in K] for l in D],0).argmin()]; kw,km=aj(wc),aj(mc); print('numero ajustado: WL27 %+.3f | mix_337 %+.3f'%(kw,km))
def bo(d):
    h=np.random.default_rng(7); B=[]
    for l in D: m=L==l; u,w=np.unique(gr[m],return_inverse=True); a,n=np.bincount(w,d[m]),np.bincount(w); i=h.integers(0,len(u),(20000,len(u))); B.append(a[i].sum(1)/n[i].sum(1))
    return '%+.3f [%+.3f, %+.3f]'%(pc(np.mean([d[L==l].mean() for l in D])),*pc(np.quantile(np.mean(B,0),[.025,.975])))
j=np.isin(we['sel'],me['sel']); assert j.sum()==len(me['sel']); W=lambda k:nll(we,k).reshape(340,-1)[:,j].astype('d').mean(1); M=lambda k:nll(me,k).reshape(340,-1).astype('d').mean(1)
print('mismas posiciones, seis idiomas, en tanto por ciento:\n  WL27 con %+.3f'%kw,bo(W(kw)-W(0)),'\n  mix_337 con el mismo',bo(M(kw)-M(0)),'\n  mix_337 con el suyo',bo(M(km)-M(0)),'\n  lo que gana WL27 de mas, cada uno con el suyo',bo(W(kw)-W(0)-M(km)+M(0)),'\n  WL27 corregido - mix_337 corregido',bo(W(kw)-M(km)),'| sin corregir ninguno',bo(W(0)-M(0)))
