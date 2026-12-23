"""Auditoria 30. Rehace las razones de KL y separa la perdida segun si la ficha verdadera tiene su fila en Q6_K. Solo lee resultados3.npz y seleccion3.npz."""
import os,numpy as np
c=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/wl28_salida'; R=np.load(c+'/resultados3.npz'); m=np.load(c+'/seleccion3.npz')['mix_337']; L,G,y=R['idioma'],R['grupo'],R['y']; g=np.random.default_rng(11); D=['en','es','zh','ko','ar','hi']; F=['fr','de','ja','ru','codigo']; W={}
for l in D+F: i=np.flatnonzero(L==l); u,v=np.unique(G[i],return_inverse=True); W[l]=(i,g.multinomial(len(u),np.ones(len(u))/len(u),20000)[:,v].astype('d'))
def media(x,n,ls): return np.mean([x[W[l][0]].sum()/n[W[l][0]].sum() for l in ls]),np.mean([(W[l][1]@x[W[l][0]])/np.maximum(W[l][1]@n[W[l][0]],1e-9) for l in ls],0)
f=lambda p,b:'%.3f [%.3f %.3f]'%(p,*np.percentile(b,[2.5,97.5])); n=np.full(340,256.); U=~m[y]; s=lambda k:R[k].astype('d')
for q,ls in(('dentro',D),('fuera',F)):
    for r in('q5im','q6','q5','q6im'): a,A=media(s('kl_mix_337').sum(1),n,ls); b,B=media(s('kl_'+r).sum(1),n,ls); print(q,'razon KL mix_337 /',r,f(a/b,A/B))
    print(q,'ficha verdadera con fila protegida, por idioma',{l:round(float((~U)[L==l].mean()),3) for l in ls})
    for t,C in(('NO protegida',U),('protegida',~U)):
        for a,b in(('mix_337','q5im'),('mix_337','q4im'),('mix_337','orig'),('q5im','orig'),('q4im','orig')): p,B=media(((s('nll_'+a)-s('nll_'+b))*C).sum(1),C.sum(1).astype('d'),ls); print('  %s, n=%d, ficha %s: NLL %s - %s, x1000 nat'%(q,C[np.isin(L,ls)].sum(),t,a,b),f(1000*p,1000*B))
