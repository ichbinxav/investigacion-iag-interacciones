import numpy as np, json, itertools
import time
from sklearn.datasets import load_breast_cancer
src=open('comprueba.py').read(); i=src.index('def conf('); j=src.index('bc=load_breast_cancer()'); exec(src[i:j])
bc=load_breast_cancer(); idx=np.random.default_rng(0).permutation(569); aj,ex=idx[:379],idx[379:]; y=bc.target; R={}
for nom,med in (('mediana_todos',np.median(bc.data,0)),('mediana_ajuste',np.median(bc.data[aj],0))):
    X=(bc.data>med).astype(int); C=conf(X[aj],y[aj]); Cm=minim(C)
    for k in (11,10,9):
        n=[0]
        try: s=existe(Cm,k,time.time()+9,n)
        except Lento: s='sin terminar'
        d=dict(k=k,juego=s,nodos=n[0])
        if isinstance(s,list):
            m=sum(1<<q for q in s); d['deja_sin_separar']=sum(1 for c in C if not c&m); tab={}
            for i in aj: tab.setdefault(tuple(X[i,s]),set()).add(y[i])
            d['examen_nuevo']=sum(tuple(X[i,s]) not in tab for i in ex); d['examen_contradice']=sum(tuple(X[i,s]) in tab and y[i] not in tab[tuple(X[i,s])] for i in ex)
        R[f'{nom}_{k}']=d; print(nom,d,flush=True)
json.dump(R,open('cancer_k.json','w'),indent=1,default=str)
