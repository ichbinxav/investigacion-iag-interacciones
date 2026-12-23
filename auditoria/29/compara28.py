"""Uso: compara28.py RAIZ parcial.npz"""
import sys,numpy as np
z=np.load(sys.argv[2]); R=np.load(sys.argv[1]+'/wl28_salida/resultados3.npz'); assert z['a']==152064; s=z['sel']; assert (R['y'][:,s].ravel()==z['y']).all()
W=z['nll'].reshape(340,-1).astype('d'); L=R['idioma']; gr=R['grupo']; pc=lambda x:100*np.expm1(x); D6=['en','es','zh','ko','ar','hi']; F=['fr','de','ja','ru','codigo']
N={k:R['nll_'+k][:,s].astype('d').mean(1) for k in('orig','q4im','mix_337','q5im','q5','q6')}; w=W.mean(1); print('predicciones',W.size)
def bo(d,l,h):
    m=L==l; u,v=np.unique(gr[m],return_inverse=True); a,n=np.bincount(v,d[m]),np.bincount(v); i=h.integers(0,len(u),(20000,len(u))); return a[i].sum(1)/n[i].sum(1)
for nom,ls in(('seis idiomas',D6),('fuera',F)):
    print('\n'+nom)
    for k in N:
        d=w-N[k]; h=np.random.default_rng(7); B=[bo(d,l,h) for l in ls]; q=lambda b:pc(np.quantile(b,[.025,.975])); print(f'  WL27 - {k:8s} %+.2f [%+.2f, %+.2f]'%(pc(np.mean([d[L==l].mean() for l in ls])),*q(np.mean(B,0))),{l:'%+.2f [%+.2f, %+.2f]'%(pc(d[L==l].mean()),*q(b)) for l,b in zip(ls,B)})
    m=np.isin(L,ls); o=R['ok_orig'][m][:,s]; print('  aciertos: original',int(o.sum()),'| WL27',int((z['PR']==z['y']).reshape(340,-1)[m].sum()),{k:int(R['ok_'+k][m][:,s].sum()) for k in('mix_337','q5im','q5')})
# dano segun la palabra correcta este o no a 8 bits, en los datos de WL27
r=np.load(sys.argv[1]+'/wl27_prueba/resultados_nuevos.npz'); T=np.load(sys.argv[1]+'/wl27_prueba/nuevos.npy'); import json; I=np.array([x['idioma'] for x in json.load(open(sys.argv[1]+'/wl27_prueba/nuevos.json'))]); p=z['hi'][T[:,1:]]; e=r['nll_wl27'].astype('d')-r['nll_fp16']; g=r['nll_int4'].astype('d')-r['nll_fp16']
print('\nexamen WL27: % de palabras correctas a 8 bits, dano medio (ln) con proteccion y sin ella; y el de 4 bits en las mismas')
for l in D6: m=I==l; print(' ',l,'%.1f'%(100*p[m].mean()),'%+.4f %+.4f'%(e[m][p[m]].mean(),e[m][~p[m]].mean()),'| 4 bits %+.4f %+.4f'%(g[m][p[m]].mean(),g[m][~p[m]].mean()))
