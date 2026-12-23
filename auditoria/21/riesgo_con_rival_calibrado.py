"""Repite risk64 (LXIV) con un prompt largo cuyo umbral se calibra SOLO en las 400 filas de calibracion.
Uso: py riesgo_con_rival_calibrado.py ruta/sentiment_individual.csv   (400 calibracion / 1600 evaluacion, como el original)"""
import sys,numpy as np,pandas as pd
from scipy.stats import beta,binomtest,rankdata
d=pd.read_csv(sys.argv[1]);y=d.gold.values.astype(bool);C=np.arange(len(d))<400;E=~C
def auc(m,s):
    r=rankdata(m[s]);p=y[s];n=p.sum();return (r[p].sum()-n*(n+1)/2)/(n*(~p).sum())
def corte(m):                       # corte que mas acierta en calibracion (centro del empate)
    v=np.sort(m[C]);g=np.r_[v[0]-1,(v[1:]+v[:-1])/2,v[-1]+1]
    a=np.array([((m[C]>t)==y[C]).mean() for t in g]);return float(np.median(g[a==a.max()]))
F,Sh=d.full_margin.values,d.short_margin.values
print('aciertos en evaluacion /1600')
P={}
for k,m in (('largo',F),('corto',Sh),('sin ejemplos',d.zero_margin.values)):
    t=corte(m);P[k]=(m>0,m>t,t)
    print(f'  {k:13s} corte 0: {((m>0)==y)[E].sum():5d}  corte calibrado {t:+.3f}: {((m>t)==y)[E].sum():5d}  AUC {auc(m,E):.4f}  dice "+" con corte 0: {(m>0)[E].mean():.1%}')
def up(k,n,de):return 1. if k==n else float(beta.ppf(1-de,k+1,n-k))
T=[0,.25,.5,.75,1,1.5,2,3,4,5,6,8,np.inf]
for nom,full,short,cen in (('ORIGINAL (corte 0 en ambos)',F>0,Sh>0,0.),('CALIBRADO en ambos',P['largo'][1],P['corto'][1],P['corto'][2])):
    print(nom);print(' umbral cal_perd cota95  | ev_perd ev_gana aciertos neto ahorro')
    for t in T:
        re=np.abs(Sh-cen)<=t;o=np.where(re,full,short)
        L=(full==y)&(o!=y);G=(full!=y)&(o==y);k=L[C].sum()
        print(f'{t:6} {k:6d} {up(k,400,.05/13):8.4f} | {L[E].sum():5d} {G[E].sum():6d} {(o==y)[E].sum():7d} {G[E].sum()-L[E].sum():+5d} {1-(45*1600+117*re[E].sum())/(117*1600):+.3f}')
    L=((full==y)&(short!=y))[E].sum();G=((full!=y)&(short==y))[E].sum();print(' corto contra largo: gana',G,'pierde',L,'McNemar p=%.3g'%binomtest(G,G+L).pvalue)
