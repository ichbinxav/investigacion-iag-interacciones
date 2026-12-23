import numpy as np
R=np.load('wl28_salida/desarrollo.npz'); L=R['idioma']; LG=['en','es','zh','ko','ar','hi']; o=R['nll_orig'].astype('d').mean(1); g=np.random.default_rng(7); N=[k[3:] for k in R.files if k.startswith('kl_')]
MB=lambda k: {'q5k':374.7,'wl27':366.2,'4 bits':281.0,'8 bits':553.5}.get(k) or 281.0+int(k.split('_')[1])*1792/1e6
IX=[np.flatnonzero(L==l) for l in range(6)]; S=[np.stack([i[g.integers(0,len(i),(20000,len(i)))] for i in IX])][0]
def med(v): return np.array([v[i].mean() for i in IX])
print('%-14s %5s | KL x1000 por idioma'%('','MB'),*['%6s'%l for l in LG],'| media | PPL% por idioma','| media | PPL frente a Q5_K media [IC95] | peor idioma lim.sup')
for k in N:
    kl=R['kl_'+k].astype('d').mean(1); d=R['nll_'+k].astype('d').mean(1)-o; e=R['nll_'+k].astype('d').mean(1)-R['nll_q5k'].astype('d').mean(1); b=e[S].mean(2); m=b.mean(0); u=np.percentile(b,97.5,1)
    print('%-14s %5.0f |'%(k,MB(k)),*['%6.2f'%(1000*x) for x in med(kl)],'| %6.2f |'%(1000*med(kl).mean()),*['%+5.2f'%(100*np.expm1(x)) for x in med(d)],'| %+5.2f | %+5.2f [%+5.2f,%+5.2f] | %+5.2f'%(100*np.expm1(med(d).mean()),*(100*np.expm1(x) for x in(med(e).mean(),*np.percentile(m,[2.5,97.5]),u.max()))))
