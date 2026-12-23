"""Veredicto WL28 v3. uso: analisis3.py resultados.npz PRINCIPAL [tokenizer.json]   (PRINCIPAL = nombre del archivo examinado, p. ej. mix_337)
Intervalos del 95 %: 20.000 remuestreos de grupos de textos parecidos dentro de cada idioma, semilla 7; cada idioma pesa igual. Razon de KL = razon de las medias."""
import sys,os,json,numpy as np
c=os.path.dirname(os.path.abspath(__file__)); R=np.load(sys.argv[1]); PR=sys.argv[2]; L=R['idioma']; GR=R['grupo']; DENTRO=['en','es','zh','ko','ar','hi']; FUERA=['fr','de','ja','ru','codigo']; g=np.random.default_rng(7); pc=lambda x:100*np.expm1(x); f=lambda k:R[k].astype('d').mean(1); MARGEN=.15
BR=[k[3:] for k in R.files if k.startswith('kl_')]; tam=lambda k:{'q4':306.6,'q5':374.7,'q6':447.1}.get(k[:2]) or os.path.getsize(f'{c}/{k}.bin')/1e6
X={}
for l in DENTRO+FUERA:
    i=np.flatnonzero(L==l); u,v=np.unique(GR[i],return_inverse=True); P=np.zeros((20000,len(i)),'f4')
    for t,s in enumerate(g.integers(0,len(u),(20000,len(u)))): P[t]=np.bincount(s,minlength=len(u))[v]
    X[l]=(i,P/P.sum(1,keepdims=True)); print(l,len(i),'textos',len(u),'grupos',end=' | ')
med=lambda v,ls:np.array([v[X[l][0]].mean() for l in ls]); bo=lambda v,ls:np.stack([X[l][1]@v[X[l][0]] for l in ls]); q=lambda v:[float(z) for z in np.percentile(v,[2.5,97.5])]
def cmp(a,b,ls):
    d=f('nll_'+a)-f('nll_'+b); D=bo(d,ls); m=med(d,ls); ka,kb=f('kl_'+a),f('kl_'+b); A,B=bo(ka,ls),bo(kb,ls); ra,rb=med(ka,ls),med(kb,ls)
    return dict(ppl=[pc(m.mean()),*map(pc,q(D.mean(0)))],kl=[ra.mean()/rb.mean(),*q(A.mean(0)/B.mean(0))],ppl_idioma={l:[pc(m[j]),*map(pc,q(D[j]))] for j,l in enumerate(ls)},kl_idioma={l:[ra[j]/rb[j],*q(A[j]/B[j])] for j,l in enumerate(ls)})
for n,ls in(('SEIS IDIOMAS CALIBRADOS',DENTRO),('FUERA DE LA CALIBRACION',FUERA)):
    print('\n\n##',n); m=np.isin(L,ls)
    for k in BR:
        d=f('nll_'+k)-f('nll_orig'); D=q(bo(d,ls).mean(0)); print('%-8s %5.1f MB | PPL frente al original %+.2f%% [%+.2f, %+.2f]'%(k,tam(k),pc(med(d,ls).mean()),pc(D[0]),pc(D[1])),{l:round(pc(v),2) for l,v in zip(ls,med(d,ls))},'| KL x1000 %.2f'%(1000*med(f('kl_'+k),ls).mean()),{l:round(1000*v,2) for l,v in zip(ls,med(f('kl_'+k),ls))},'| misma primera palabra %.2f%%'%(100*R['igual_'+k][m].mean()),'| aciertos %+d de %d'%(int(R['ok_'+k][m].sum())-int(R['ok_orig'][m].sum()),R['ok_orig'][m].size))
PAR=[('dentro',a,b) for a in [k for k in BR if k[0]!='q'] for b in('q5im','q6','q5','q4im')]+[('fuera',a,b) for a in [k for k in BR if k[0]!='q'] for b in('q5','q5im','q6','q4im')]; LS=dict(dentro=DENTRO,fuera=FUERA)
C={f'{n}: {a} / {b}':cmp(a,b,LS[n]) for n,a,b in PAR}; F=lambda v,s='+':('%'+s+'.2f [%'+s+'.2f, %'+s+'.2f]')%tuple(v)
for k,r in C.items(): print('\n'+k,'| PPL %',F(r['ppl']),'| razon KL',F(r['kl'],'')); print('   PPL',{l:F(v) for l,v in r['ppl_idioma'].items()}); print('   KL ',{l:F(v,'') for l,v in r['kl_idioma'].items()})
lim=lambda v,t:'cumple' if v[2]<t else 'no cumple' if v[1]>t else 'no demostrado'   # intervalo entero por debajo / entero por encima / cruza el limite
def junta(*z): return 'no cumple' if 'no cumple' in z else 'no demostrado' if 'no demostrado' in z else 'cumple'
a,b,s,o,oc=(C[k%PR] for k in('dentro: %s / q5im','dentro: %s / q4im','dentro: %s / q6','fuera: %s / q5','fuera: %s / q5im'))
V={'1 PRINCIPAL. Frente a Q5_K calibrado: perplejidad media dentro del margen y menos KL en la media y en cada idioma':junta(lim(a['ppl'],MARGEN),lim(a['kl'],1),*(lim(v,1) for v in a['kl_idioma'].values())),
'2 secundario. Las filas elegidas aportan sobre Q4_K calibrado':junta(lim(b['ppl'],0),lim(b['kl'],1)),
'3 secundario. Frente a Q6_K sin calibrar: perplejidad media dentro del margen y menos KL media':junta(lim(s['ppl'],MARGEN),lim(s['kl'],1)),
'4 secundario. Fuera de la calibracion, frente a Q5_K sin calibrar: perplejidad media dentro del margen y menos KL media':junta(lim(o['ppl'],MARGEN),lim(o['kl'],1))}
print('\nVEREDICTO',PR,json.dumps(V,ensure_ascii=False,indent=1)); print('Se lee junto al 4: fuera, frente a Q5_K CALIBRADO: PPL %',F(oc['ppl']),'razon KL',F(oc['kl'],''))
MAL={k:dict(perplejidad_peor=[l for l,v in r['ppl_idioma'].items() if v[1]>0],kl_peor=[l for l,v in r['kl_idioma'].items() if v[1]>1],kl_sin_diferencia_demostrada=[l for l,v in r['kl_idioma'].items() if v[1]<=1<=v[2]]) for k,r in C.items()}
for k,v in MAL.items(): print('peor demostrado |',k,'| perplejidad:',v['perplejidad_peor'] or 'ninguno','| KL:',v['kl_peor'] or 'ninguno','| KL sin diferencia demostrada:',v['kl_sin_diferencia_demostrada'] or 'ninguno')
sr={z:cmp(PR,z,[l for l in FUERA if l!='ru']) for z in('q5','q5im')}
for z,r in sr.items(): print('Sensibilidad, fuera sin ruso, frente a',z,'| PPL %',F(r['ppl']),'| razon KL',F(r['kl'],''))
json.dump(dict(principal=PR,margen_ppl=MARGEN,veredicto=V,comparaciones=C,peor_demostrado=MAL,fuera_sin_ruso=sr),open(sys.argv[1].replace('.npz','.json'),'w'),default=float,indent=1,ensure_ascii=False)
if len(sys.argv)>3:
    from tokenizers import Tokenizer
    T=Tokenizer.from_file(sys.argv[3]); y=R['y']; W={int(u):T.decode([int(u)]) for u in np.unique(y)}; vis=np.load(c+'/seleccion3.npz')['vistas']; num=np.vectorize(lambda u:any(z.isdigit() for z in W[u]))(y); may=np.vectorize(lambda u:W[u][:1]==' ' and W[u][1:2].isupper())(y)&np.isin(L,['en','es','fr'])[:,None]; print('\nDescriptivo: cambio de perdida (ln) frente al original')
    for n,m in(('numeros',num),('mayuscula tras espacio, en es fr',may),('no vistas al calibrar',~vis[y])): print('  %-34s %6d'%(n,m.sum()),{k:round(float((R['nll_'+k].astype('d')-R['nll_orig'])[m].mean()),4) for k in BR})
