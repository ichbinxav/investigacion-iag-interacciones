"""Igual que fase_a.py apartado 1, pero con mitades seguidas (0-31 / 32-63) y en bloques de 8, por si ventanas vecinas son del mismo texto."""
import numpy as np
t=open('fase_a.py').read(); g={'__file__':'fase_a.py'}; exec(compile(t[:t.index("print('bases:'")],'a','exec'),g)
S,bd,G=g['S'],g['bd'],g['G']
for nom,A in (('pares/impares',np.arange(0,64,2)),('seguidas',np.arange(32)),('bloques de 8',np.array([i for i in range(64) if i//8%2==0]))):
    B=np.setdiff1d(np.arange(64),A)
    for a,b in (('partida','sencillo'),('partida','r1'),('partida','r5'),('sencillo','r1')):
        toc={k for k in G if any((bd[a][n]!=bd[b][n]).any() for n in G[k])}; ks=[k for k in S[a] if k in S[b] and k[0] not in toc]
        X=np.array([S[a][k][0] for k in ks]); Y=np.array([S[b][k][0] for k in ks]); rho=lambda i:(X[:,i].mean(1)*Y[:,i].mean(1)).sum()/(X[:,i].mean(1)**2).sum()
        e1=(Y[:,A]-rho(B)*X[:,A]).mean(1); e2=(Y[:,B]-rho(A)*X[:,B]).mean(1); r=np.random.default_rng(1); bs=[np.corrcoef(e1[i],e2[i])[0,1] for i in (r.integers(0,len(ks),len(ks)) for _ in range(2000))]
        print(nom,a,b,len(ks),'fiabilidad %+.2f [%+.2f a %+.2f]'%(np.corrcoef(e1,e2)[0,1],*np.percentile(bs,[2.5,97.5])))
