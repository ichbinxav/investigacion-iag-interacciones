"""Analisis del preregistro. Escrito antes de tener resultados."""
import json,sys,numpy as np
r=np.load('resultados_nuevos.npz'); L=np.array([x['idioma'] for x in json.load(open('nuevos.json'))]); N=dict(fp16='Original',wl27='WL27',int4='4 bits',q5k='Q5_K')
def ic(d,s=7):
    i=np.random.default_rng(s).integers(0,len(d),(20000,len(d))); b=d[i].mean(1); return [100*(np.exp(z)-1) for z in(d.mean(),*np.quantile(b,[.025,.975]))]
S={}
for l in('en','es','zh','ko','ar','hi'):
    m=L==l; P={k:r['nll_'+k][m].astype('d').mean(1) for k in N}; O={k:r['ok_'+k][m] for k in N}; print(f'\n{l}  {m.sum()} documentos'); S[l]={}
    for k in N:
        q=dict(ppl=float(np.exp(P[k].mean())),aciertos=int(O[k].sum()))
        if k!='fp16': q.update(cambio=ic(P[k]-P['fp16']),pierde=int((O['fp16']&~O[k]).sum()),gana=int((~O['fp16']&O[k]).sum()))
        S[l][k]=q; print(f"  {N[k]:9s} PPL {q['ppl']:9.3f} aciertos {q['aciertos']}",(' cambio %+.2f%% [%+.2f, %+.2f]'%tuple(q['cambio'])+f" pierde {q['pierde']} gana {q['gana']}") if k!='fp16' else '')
    for x,y in(('wl27','int4'),('wl27','q5k'),('int4','q5k')): S[l][x+'-'+y]=ic(P[x]-P[y]); print('  %s frente a %s: %+.2f%% [%+.2f, %+.2f]'%(N[x],N[y],*S[l][x+'-'+y]))
json.dump(S,open('resumen_nuevos.json','w'),indent=1)
en=S['en']; print('\nCALIDAD WL27 (ingles <2):',en['wl27']['cambio'][2]<2,'| 4 bits:',en['int4']['cambio'][2]<2); 
for k in('wl27','int4'): print('SIN DAÑO OCULTO',N[k],{l:S[l][k]['cambio'][2]<5 for l in S if l!='en'})
print('PRODUCTO PROPIO (gana a 4 bits y a Q5_K):',en['wl27-int4'][2]<0 and en['wl27-q5k'][2]<0)
