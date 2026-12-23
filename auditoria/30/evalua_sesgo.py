"""Auditoria 30. Compara mix_337 tal cual, con la correccion cerrada por fila (alfa) y con un solo numero global delta elegido SOLO en desarrollo.
uso: evalua_sesgo.py tmp"""
import sys,os,numpy as np
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/wl28_salida'; T=sys.argv[1]
M=np.load(R+'/seleccion3.npz')['mix_337']; g=np.random.default_rng(30); D=['en','es','zh','ko','ar','hi']; F=['fr','de','ja','ru','codigo']
def carga(c):
    X=dict(np.load(f'{T}/{c}.npz')); assert X['hecho'][:19].all(); return X
de,ex=carga('desarrollo2'),carga('examen4'); Z=np.load(R+'/desarrollo3.npz'); E=np.load(R+'/resultados3.npz')
od=Z['nll_orig'][:,::2].ravel().astype('d'); bd=Z['nll_mix_im_337'][:,::2].ravel(); oe=E['nll_orig'][:,::4].ravel().astype('d'); be=E['nll_mix_337'][:,::4].ravel()
def nll(X,dl=0,alfa=False):
    u=~M[X['y']]; lU=X['lUa'] if alfa else X['lU']; zt=X['zta'] if alfa else X['zt']; return np.logaddexp(X['lP'],lU+dl)-zt-dl*u
print('repeticion de la NLL publicada, diferencia maxima: desarrollo %.6f examen %.6f'%(abs(nll(de)-bd).max(),abs(nll(ex)-be).max()))
a=ex['alfa'][~M]; print('alfa-1 en filas Q4_K x1000: mediana %.2f, p5 %.2f, p95 %.2f'%tuple(1000*(np.percentile(a,[50,5,95])-1)))
ld=np.repeat(Z['idioma'],128); ud=~M[de['y']]
gr=np.arange(0,.1201,.0025); s=[np.mean([((nll(de,x)-od)[ld==l]**2).mean() for l in range(6)]) for x in gr]; dl=gr[int(np.argmin(s))]; print('delta elegido en desarrollo (minimo desvio cuadratico frente al original): %.4f'%dl,'| criterio x1e6 con 0: %.1f, elegido: %.1f'%(1e6*s[0],1e6*min(s)))
L=np.repeat(E['idioma'],64); G=E['grupo']; W={}
for l in D+F:
    i=np.flatnonzero(E['idioma']==l); u,v=np.unique(G[i],return_inverse=True); W[l]=(i,g.multinomial(len(u),np.ones(len(u))/len(u),10000)[:,v].astype('d'))
def ic(x,c,ls):
    x=(x*c).reshape(340,64).sum(1); c=c.reshape(340,64).sum(1).astype('d'); P=np.mean([x[W[l][0]].sum()/c[W[l][0]].sum() for l in ls]); B=np.mean([(W[l][1]@x[W[l][0]])/np.maximum(W[l][1]@c[W[l][0]],1e-9) for l in ls],0); return (P,*np.percentile(B,[2.5,97.5]))
U=~M[ex['y']]; V={'tal cual':nll(ex),'alfa cerrada':nll(ex,alfa=True),'delta global':nll(ex,dl)}
for n,ls in(('DENTRO',D),('FUERA',F)):
    print('\n',n,'fichas no protegidas',int(U[np.isin(L,ls)].sum()),'de',int(np.isin(L,ls).sum()))
    for k,v in V.items():
        e=v-oe; t=np.ones(len(e),bool); print('  %-13s'%k,'| cambio NLL x1000: todas %+.2f [%+.2f %+.2f]'%tuple(1000*z for z in ic(e,t,ls)),'no protegidas %+.1f [%+.1f %+.1f]'%tuple(1000*z for z in ic(e,U,ls)),'protegidas %+.2f [%+.2f %+.2f]'%tuple(1000*z for z in ic(e,~U,ls)),'| desvio cuadratico x1e6 %.0f [%.0f %.0f]'%tuple(1e6*z for z in ic(e**2,t,ls)))
        if k!='tal cual': print('                 menos tal cual: NLL x1000 %+.2f [%+.2f %+.2f]'%tuple(1000*z for z in ic(v-V['tal cual'],t,ls)),'desvio cuadratico x1e6 %+.0f [%+.0f %+.0f]'%tuple(1e6*z for z in ic(e**2-(V['tal cual']-oe)**2,t,ls)))
