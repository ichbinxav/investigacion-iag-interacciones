"""Un numero sumado a los logits de las filas de 4 bits de WL27. Se ajusta en calibracion y se mide en el examen de WL28. Uso: corrige_desfase.py RAIZ cal.npz ex.npz ex4.npz"""
import sys,json,numpy as np
A=sys.argv[1]; c,e,o=(np.load(f) for f in sys.argv[2:5]); assert c['a']==e['a']==152064
nll=lambda z,k:np.logaddexp(z['L8'],z['L4']+k)-z['TG']-k*z['t4']
print('repite la primera medicion: diferencia maxima',np.abs(nll(e,0)-o['nll']).max())
J=json.load(open(A+'/wl27_prueba/nuevos.json')); I=json.load(open(A+'/wl28_salida/calib.json'))['indices']; T=np.load(A+'/wl27_prueba/nuevos.npy'); assert (T[I]==np.load(A+'/wl28_salida/calib.npy')).all(); C=np.repeat([J[i]['idioma'] for i in I],len(c['sel']))
R=np.load(A+'/wl28_salida/resultados3.npz'); L=R['idioma']; gr=R['grupo']; s=e['sel']; D=['en','es','zh','ko','ar','hi']; F=['fr','de','ja','ru','codigo']; K=np.linspace(-.3,.3,601); pc=lambda x:100*np.expm1(x)
v=np.array([[nll(c,k)[C==l].mean() for l in D] for k in K]); k1=K[v.mean(1).argmin()]; kl=dict(zip(D,K[v.argmin(0)])); print('numero comun',round(k1,3),'| por idioma',{a:round(b,3) for a,b in kl.items()},'| mejora en su propio ajuste %.3f %%'%(-pc(v.mean(1).min()-v[300].mean())))
def bo(d,ls):
    h=np.random.default_rng(7); B=[]
    for l in ls: m=L==l; u,w=np.unique(gr[m],return_inverse=True); a,n=np.bincount(w,d[m]),np.bincount(w); i=h.integers(0,len(u),(20000,len(u))); B.append(a[i].sum(1)/n[i].sum(1))
    return '%+.3f [%+.3f, %+.3f]'%(pc(np.mean([d[L==l].mean() for l in ls])),*pc(np.quantile(np.mean(B,0),[.025,.975])))
S=lambda x:x.reshape(340,-1).astype('d').mean(1); b=S(nll(e,0)); n=S(nll(e,k1)); kk=np.repeat([kl.get(l,k1) for l in L],len(s)); p=S(nll(e,kk)); O={k:R['nll_'+k][:,s].astype('d').mean(1) for k in('orig','mix_337','q4im')}
for nom,ls in(('seis idiomas',D),('fuera',F)): 
    print(nom,'| WL27 - original',bo(b-O['orig'],ls),'| corregido - original',bo(n-O['orig'],ls),'\n   corregido - WL27',bo(n-b,ls),'| por idioma - WL27',bo(p-b,ls),'\n   corregido - mix_337',bo(n-O['mix_337'],ls),'| corregido - Q4_K calibrado',bo(n-O['q4im'],ls))
print({l:round(pc((n-b)[L==l].mean()),3) for l in D+F})
