import sys,numpy as np
R=np.load(sys.argv[1]); L=R['idioma']; LG=['en','es','zh','ko','ar','hi']; g=np.random.default_rng(7); I=[np.flatnonzero(L==l) for l in range(6)]; X=[i[g.integers(0,len(i),(20000,len(i)))] for i in I]; f=lambda k:R[k].astype('d').mean(1); m=lambda v:np.array([v[i].mean() for i in I]); B=lambda v:np.stack([v[x].mean(1) for x in X]).mean(0)
MB=dict(q4=306.6,q5=374.7,q6=447.1)
for ref in('q5','q5im'):
    print('\nfrente a',ref); kr,nr=f('kl_'+ref),f('nll_'+ref)
    for k in [k[3:] for k in R.files if k.startswith('kl_')]:
        s=k.replace('FUERA_',''); mb=MB.get(s[:2]) or float(s[-3:]); v=f('kl_'+k); d=f('nll_'+k)-nr; b=B(d); r=B(v)/B(kr); print('%-18s %5.0f MB | KLx1000 %6.2f'%(k,mb,1000*m(v).mean()),np.round(1000*m(v),2),'| razon KL %.2f [%.2f, %.2f] | PPL %+.2f [%+.2f, %+.2f]'%(m(v).mean()/m(kr).mean(),*np.percentile(r,[2.5,97.5]),*(100*np.expm1(q) for q in(m(d).mean(),*np.percentile(b,[2.5,97.5])))),'| vs original %+.2f'%(100*np.expm1(m(f('nll_'+k)-f('nll_orig')).mean())))
