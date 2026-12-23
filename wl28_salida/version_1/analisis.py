"""Veredicto WL28. Intervalos del 95 % remuestreando documentos dentro de cada idioma (20.000, semilla 7), mismo peso por idioma."""
import sys,json,numpy as np
from tokenizers import Tokenizer
R=np.load(sys.argv[1]); L=R['idioma']; LG=['en','es','zh','ko','ar','hi']; I=[np.flatnonzero(L==l) for l in LG]; g=np.random.default_rng(7); X=[i[g.integers(0,len(i),(20000,len(i)))] for i in I]; f=lambda k:R[k].astype('d').mean(1); pc=lambda x:100*np.expm1(x)
MB={'wl28_15000':310.3,'wl28_30000':337.3,'wl28_45972':366.2,'frec_30000':337.3,'ingles_30000':337.3,'int4':283.2,'q5k':374.7,'wl27':366.2}
def dif(a,b):
    d=f('nll_'+a)-f('nll_'+b); s=np.stack([d[x].mean(1) for x in X]); m=np.array([d[i].mean() for i in I]); q=lambda v:tuple(pc(np.percentile(v,[2.5,97.5]))); return dict(media=pc(m.mean()),ic=q(s.mean(0)),idioma={l:(pc(m[j]),*q(s[j])) for j,l in enumerate(LG)})
def raz(a,b):
    A,B=f('kl_'+a),f('kl_'+b); sa,sb=(np.stack([v[x].mean(1) for x in X]) for v in(A,B)); m=lambda v:np.array([v[i].mean() for i in I]); return dict(razon=m(A).mean()/m(B).mean(),ic=tuple(np.percentile(sa.mean(0)/sb.mean(0),[2.5,97.5])),idioma={l:(m(A)[j]/m(B)[j],*np.percentile(sa[j]/sb[j],[2.5,97.5])) for j,l in enumerate(LG)})
t=lambda v:'%+.2f [%+.2f, %+.2f]'%tuple(v)
for k in MB:
    d=dif(k,'orig'); kl=[1000*f('kl_'+k)[i].mean() for i in I]; print('%-13s %5.1f MB | PPL frente al original %% %s'%(k,MB[k],t((d['media'],*d['ic']))),{l:round(v[0],2) for l,v in d['idioma'].items()},'| KL x1000 %.2f'%np.mean(kl),np.round(kl,2),'| aciertos %+d'%(R['ok_'+k].sum()-R['ok_orig'].sum()))
V={}
for a,b in(('wl28_30000','q5k'),('wl28_45972','q5k'),('wl28_15000','q5k'),('wl28_45972','wl27'),('wl28_30000','frec_30000'),('wl28_30000','ingles_30000')):
    d,r=dif(a,b),raz(a,b); V[a+'/'+b]=dict(ppl=d,kl=r); print('\n',a,'frente a',b,'| PPL %',t((d['media'],*d['ic'])),'| KL razon %.2f [%.2f, %.2f]'%(r['razon'],*r['ic'])); print('    PPL',{l:t(v) for l,v in d['idioma'].items()}); print('    KL ',{l:'%.2f [%.2f, %.2f]'%v for l,v in r['idioma'].items()})
def iguala(k): d,r=V[k+'/q5k']['ppl'],V[k+'/q5k']['kl']; return bool(d['ic'][1]<.2 and max(v[2] for v in d['idioma'].values())<1 and r['ic'][1]<1)
e=V['wl28_45972/q5k']; ve=dict(iguala_337=iguala('wl28_30000')); ve['iguala_310']=ve['iguala_337'] and iguala('wl28_15000'); ve['gana_366']=bool(e['ppl']['ic'][1]<0 and max(v[2] for v in e['ppl']['idioma'].values())<1 and e['kl']['ic'][1]<1)
x=V['wl28_30000/ingles_30000']; no=[j for j in range(6) if j]; d=f('nll_wl28_30000')-f('nll_ingles_30000'); s=np.stack([d[X[j]].mean(1) for j in no]).mean(0); ve['varios_idiomas_aporta']=bool(np.percentile(s,97.5)<0); ve['sensibilidad_aporta']=bool(V['wl28_30000/frec_30000']['kl']['ic'][1]<1); ve['mejora_wl27']=bool(V['wl28_45972/wl27']['ppl']['ic'][1]<0 and V['wl28_45972/wl27']['kl']['ic'][1]<1)
print('\nVEREDICTO',ve)
T=Tokenizer.from_file(sys.argv[2]); y=R['y']; W={int(u):T.decode([int(u)]) for u in np.unique(y)}; vis=np.load('wl28_salida/seleccion.npz')['vistas']; num=np.vectorize(lambda u:any(c.isdigit() for c in W[u]))(y); may=np.vectorize(lambda u:W[u][:1]==' ' and W[u][1:2].isupper())(y)&np.isin(L,['en','es'])[:,None]; rar=~vis[y]
print('\nDescriptivo, cambio de perdida (ln) frente al original')
for n,m in(('numeros',num),('mayuscula tras espacio, en y es',may),('no vistas al elegir filas',rar)): print('  %-34s %6d'%(n,m.sum()),{k:round(float((R['nll_'+k].astype('d')-R['nll_orig'])[m].mean()),4) for k in MB})
json.dump(dict(veredicto=ve,comparaciones=V),open(sys.argv[1].replace('.npz','.json'),'w'),default=float,indent=1)
