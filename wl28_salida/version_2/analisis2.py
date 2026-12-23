"""Veredicto WL28 v2. Intervalos del 95 %: 20.000 remuestreos de grupos de documentos parecidos dentro de cada idioma, semilla 7; cada idioma pesa igual."""
import sys,os,json,numpy as np
from tokenizers import Tokenizer
c=os.path.dirname(os.path.abspath(__file__)); R=np.load(sys.argv[1]); L=R['idioma']; GR=R['grupo']; DENTRO=['en','es','zh','ko','ar','hi']; FUERA=['fr','de','ja','ru','codigo']; LG=[l for l in DENTRO+FUERA if (L==l).any()]; g=np.random.default_rng(7); pc=lambda x:100*np.expm1(x); f=lambda k:R[k].astype('d').mean(1)
MB=dict(q5=374.7,q6=447.1,q4im=306.6,q5im=374.7,mix_320=320.0,mix_337=337.3); X={}
for l in LG:
    i=np.flatnonzero(L==l); u,v=np.unique(GR[i],return_inverse=True); P=np.zeros((20000,len(i)),'f4')
    for t,s in enumerate(g.integers(0,len(u),(20000,len(u)))): P[t]=np.bincount(s,minlength=len(u))[v]
    X[l]=(i,P/P.sum(1,keepdims=True))
med=lambda v,ls:np.array([v[X[l][0]].mean() for l in ls]); bo=lambda v,ls:np.stack([X[l][1]@v[X[l][0]] for l in ls]); q=lambda v:[float(z) for z in np.percentile(v,[2.5,97.5])]
def cmp(a,b,ls):
    d=f('nll_'+a)-f('nll_'+b); D=bo(d,ls); m=med(d,ls); ka,kb=f('kl_'+a),f('kl_'+b); A,B=bo(ka,ls),bo(kb,ls); ra,rb=med(ka,ls),med(kb,ls)
    return dict(ppl=[pc(m.mean()),*map(pc,q(D.mean(0)))],kl=[ra.mean()/rb.mean(),*q(A.mean(0)/B.mean(0))],ppl_idioma={l:[pc(m[j]),*map(pc,q(D[j]))] for j,l in enumerate(ls)},kl_idioma={l:[ra[j]/rb[j],*q(A[j]/B[j])] for j,l in enumerate(ls)})
for n,ls in(('SEIS IDIOMAS CALIBRADOS',DENTRO),('FUERA DE LA CALIBRACION',FUERA)):
    print('\n##',n)
    for k in MB:
        d=f('nll_'+k)-f('nll_orig'); D=q(bo(d,ls).mean(0)); m=np.isin(L,ls); print('%-8s %5.1f MB | PPL frente al original %+.2f%% [%+.2f, %+.2f]'%(k,MB[k],pc(med(d,ls).mean()),pc(D[0]),pc(D[1])),{l:round(pc(v),2) for l,v in zip(ls,med(d,ls))},'| KL x1000 %.2f'%(1000*med(f('kl_'+k),ls).mean()),{l:round(1000*v,2) for l,v in zip(ls,med(f('kl_'+k),ls))},'| misma primera palabra %.2f%%'%(100*R['igual_'+k][m].mean()),'| aciertos %+d de %d'%(R['ok_'+k][m].sum()-R['ok_orig'][m].sum(),R['ok_orig'][m].size))
C={n+': '+a+' / '+b:cmp(a,b,ls) for n,a,b,ls in(('dentro','mix_320','q5im',DENTRO),('dentro','mix_337','q6',DENTRO),('dentro','mix_320','q4im',DENTRO),('dentro','mix_337','q5im',DENTRO),('dentro','mix_320','q5',DENTRO),('fuera','mix_320','q5',FUERA),('fuera','mix_320','q5im',FUERA),('fuera','mix_337','q5im',FUERA),('fuera','mix_320','q4im',FUERA))}
F=lambda v,n=2:('%+.*f [%+.*f, %+.*f]' if n==2 else '%.*f [%.*f, %.*f]')%(2,v[0],2,v[1],2,v[2])
for k,r in C.items(): print('\n'+k,'| PPL %',F(r['ppl']),'| razon KL',F(r['kl'],0)); print('   PPL',{l:F(v) for l,v in r['ppl_idioma'].items()}); print('   KL ',{l:F(v,0) for l,v in r['kl_idioma'].items()})
p=C['dentro: mix_320 / q5im']; V={}
V['1 principal: 320 MB frente a Q5_K calibrado']=bool(p['ppl'][2]<.15 and p['kl'][2]<1 and max(v[2] for v in p['kl_idioma'].values())<1)
b=C['dentro: mix_320 / q4im']; V['2 las filas elegidas aportan sobre Q4_K calibrado']=bool(b['ppl'][2]<0 and b['kl'][2]<1)
s=C['dentro: mix_337 / q6']; V['3 337 MB frente a Q6_K sin calibrar']=bool(s['ppl'][2]<.15 and s['kl'][2]<1)
o=C['fuera: mix_320 / q5']; V['4 fuera de la calibracion, 320 MB frente a Q5_K sin calibrar']=bool(o['ppl'][2]<.15 and o['kl'][2]<1)
print('\nVEREDICTO',json.dumps(V,ensure_ascii=False,indent=1)); print('idiomas con perplejidad peor demostrada frente a Q5_K calibrado',[l for r in(p,C['fuera: mix_320 / q5im']) for l,v in r['ppl_idioma'].items() if v[1]>0])
json.dump(dict(veredicto=V,comparaciones=C),open(sys.argv[1].replace('.npz','.json'),'w'),default=float,indent=1,ensure_ascii=False)
if len(sys.argv)>2:
    T=Tokenizer.from_file(sys.argv[2]); y=R['y']; W={int(u):T.decode([int(u)]) for u in np.unique(y)}; vis=np.load(c+'/seleccion2.npz')['vistas']; num=np.vectorize(lambda u:any(z.isdigit() for z in W[u]))(y); may=np.vectorize(lambda u:W[u][:1]==' ' and W[u][1:2].isupper())(y)&np.isin(L,['en','es','fr'])[:,None]; print('\nDescriptivo: cambio de perdida (ln) frente al original')
    for n,m in(('numeros',num),('mayuscula tras espacio, en es fr',may),('no vistas al calibrar',~vis[y])): print('  %-34s %6d'%(n,m.sum()),{k:round(float((R['nll_'+k].astype('d')-R['nll_orig'])[m].mean()),4) for k in MB})
