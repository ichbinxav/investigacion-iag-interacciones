"""Dos redes de ocho entradas. Se enumeran todas las entradas y todos los subconjuntos."""
from itertools import product,combinations
import json,numpy as np
from analisis import OUT,write

def main():
    n=8
    networks={'anillo':[(i,(i+1)%n) for i in range(n)],
              'grupo':list(combinations(range(4),2))+[(4,5),(6,7)]}
    X=np.array(list(product([-1,1],repeat=n)))
    masks=np.array(list(product([False,True],repeat=n)))
    rows=[];result={}
    for name,pairs in networks.items():
        y=np.sum([X[:,i]*X[:,j] for i,j in pairs],axis=0)
        assert np.isclose(y.var(),8.)
        observed=[]
        for m in masks:
            ids=(X[:,m]>0)@(1<<np.arange(m.sum()))
            pred=(np.bincount(ids,weights=y)/np.bincount(ids))[ids]
            score=1-np.mean((y-pred)**2)/np.var(y)
            kept=sum(bool(m[i] and m[j]) for i,j in pairs)
            assert np.isclose(score,kept/len(pairs))
            observed.append(score)
            rows.append([name,m.sum(),' '.join(str(i+1) for i in np.flatnonzero(m)),kept,score])
        observed=np.array(observed)
        counts=masks.sum(axis=1)
        def band(b):
            sel=observed[counts==b]
            return dict(minimo=float(sel.min()),maximo=float(sel.max()),media=float(sel.mean()),n=len(sel))
        errors=[]
        for p in np.linspace(0,1,101):
            prob=(p**counts)*(1-p)**(n-counts)
            errors.append(abs(observed@prob-p**2))
        assert max(errors)<1.e-12
        result[name]={'pares':[(i+1,j+1) for i,j in pairs],'presupuestos':[band(i) for i in range(n+1)],'desviacion_max':float(max(errors))}
        print(name,band(4))
    write('redes.csv',['estructura','cantidad','entradas_conservadas','enlaces_completos','fraccion'],rows)
    (OUT/'redes.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
if __name__=='__main__':main()
