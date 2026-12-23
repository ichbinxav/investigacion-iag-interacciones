"""Interacciones y predicción. Cálculos reproducibles. Solo depende de NumPy."""
import csv, json, itertools
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'resultados'
OUT.mkdir(exist_ok=True)
def read(fn):
    with open(ROOT/'datos'/fn,encoding='utf-8') as f: return list(csv.DictReader(f))
def write(fn,cols,rows):
    with open(OUT/fn,'w',encoding='utf-8',newline='') as f:
        w=csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)

def groups_ma():
    groups={}
    for r in read('ma_medias.csv'):
        a,b=r['odor A'],r['odor B']
        x,y,z=[float(r[v]) for v in ['IA','IB','IAB']]
        if b<a: a,b,x,y=b,a,y,x
        groups.setdefault((a,b),[]).append((int(r['Repeat'] or 1),int(r['Trial']),x,y,z))
    pairs=sorted(groups)
    return pairs,[sorted(groups[p]) for p in pairs]

def complete(pairs):
    """Subconjuntos en los que están presentes todos los pares, sin imputación."""
    G={}
    for i,j in pairs:
        G.setdefault(i,set()).add(j)
        G.setdefault(j,set()).add(i)
    def visit(k,p):
        for j in sorted(p):
            k1=k+(j,)
            if len(k1)>=3: yield k1
            yield from visit(k1,{a for a in p if a>j and a in G[j]})
    idx={p:i for i,p in enumerate(pairs)}
    sets={}
    for a in visit((),set(G)): sets.setdefault(len(a),[]).append(a)
    edges={k:np.array([[idx[p] for p in itertools.combinations(s,2)] for s in ss])
           for k,ss in sorted(sets.items())}
    return sets,edges

def audit(c,sets,edges,filename=None):
    rows=[];stats={}
    for k,e in edges.items():
        G=np.tile(np.eye(k),(len(e),1,1))
        i,j=np.triu_indices(k,1)
        G[:,i,j]=G[:,j,i]=c[e]
        eig=np.linalg.eigvalsh(G)[:,0]
        q=G.sum((1,2))
        assert np.allclose(q,k+2*c[e].sum(1))
        stats[k]=dict(total=len(e),imposibles=int((eig < -1e-10).sum()),negativos_suma=int((q < -1e-10).sum()),
                  min_eig=float(eig.min()),max_eig=float(eig.max()),suma_min=float(q.min()),suma_max=float(q.max()))
        for s,v,w in zip(sets[k],eig,q): rows.append((k,' | '.join(map(str,s)),v,w,int(v < -1e-10)))
    if filename: write(filename,['k','ingredientes','autovalor_min','unos_G_unos','incompatible'],rows)
    return stats

def cosine(m):
    a,b,y=m.T
    return (y*y-a*a-b*b)/(2*a*b)

def summary(y,pred):
    ok=np.isfinite(pred)
    if not ok.any():return dict(n=0,rmse=None,mae=None)
    d=y[ok]-pred[ok]
    return dict(n=int(ok.sum()),rmse=float(np.sqrt((d*d).mean())),mae=float(np.abs(d).mean()))

def formula(X,name,t):
    b=(X*X).sum(1);cross=X.sum(1)**2-b
    if name=='VEC':
        rad=b+t*cross
        return np.sqrt(np.where(rad>=0,rad,np.nan))
    if name=='norma_p': return (X**t).sum(1)**(1/t)
    if name=='normalizada': return b/np.sqrt(b+t*cross)
    raise ValueError(name)

def fit(X,y,name):
    lo,hi={'VEC':(-1.+1e-8,1.),'norma_p':(1.,60.),'normalizada':(0.,10.)}[name]
    def loss(t):return np.mean((y-formula(X,name,t))**2)
    for it in range(52):
        a,b=(2*lo+hi)/3,(lo+2*hi)/3
        if loss(a)<=loss(b): hi=b
        else: lo=a
    return (lo+hi)/2

def cross_validate(pairs,m):
    X=m[:,:2];y=m[:,2]
    base={'maximo':X.max(1),'suma':X.sum(1),'euclidea':np.linalg.norm(X,axis=1),
          'VEC_-0.30':formula(X,'VEC',-.30)}
    names=['VEC','norma_p','normalizada']
    full={k:fit(X,y,k) for k in names}
    A=np.column_stack([np.ones(len(X)),X.mean(1),np.abs(X[:,0]-X[:,1])])
    full['recta_media']=np.linalg.lstsq(A[:,:2],y,rcond=None)[0].tolist()
    full['recta_media_diferencia']=np.linalg.lstsq(A,y,rcond=None)[0].tolist()
    training=[]
    for i,p in enumerate(pairs):
        keep=np.array([set(p).isdisjoint(q) for q in pairs])
        training.append(keep.sum())
        assert not keep[i]
        for name in names:
            beta=fit(X[keep],y[keep],name)
            base.setdefault(name,np.empty(len(X)))[i]=formula(X[i:i+1],name,beta)[0]
        base.setdefault('media_panel',np.empty(len(X)))[i]=y[keep].mean()
        for d,name in [(2,'recta_media'),(3,'recta_media_diferencia')]:
            beta=np.linalg.lstsq(A[keep,:d],y[keep],rcond=None)[0]
            base.setdefault(name,np.empty(len(X)))[i]=A[i,:d]@beta
    scores={name:summary(y,pred) for name,pred in base.items()}
    return scores,base,training,full

def external(full):
    """Usa los predictores de los artículos. La transferencia es exploratoria."""
    d=read('yan_t2.csv')
    X=1.07*np.array([[float(r['lnOAV'+str(i)] or 0.) for i in range(1,5)] for r in d])
    n=(X>0).sum(axis=1)
    y=np.array([float(r['observado']) for r in d])
    pr={k:np.array([float(r[k]) for r in d]) for k in ['MVM','SCM']}
    pr.update({k:formula(X,k,full[k]) for k in ['VEC','norma_p','normalizada']})
    pr['euclidea']=np.linalg.norm(X,axis=1)
    pr['VEC_-0.30']=formula(X,'VEC',-.3)
    write('transferencia.csv',['grupo','n','observado',*pr],zip([r['grupo'] for r in d],n,y,*pr.values()))
    return {str(k):{a:summary(y[sel],v[sel]) for a,v in pr.items()} for k,sel in [(2,n==2),(3,n==3),(4,n==4),('3y4',n>=3),('todos',n>0)]}

def exact():
    """Prueba exhaustiva. Ocho variables independientes, uniformes en {-1,1}."""
    n=8
    X=np.array(list(itertools.product([-1,1],repeat=n)))
    masks=np.array(list(itertools.product([False,True],repeat=n)))
    phi=np.array([np.prod(X[:,m],axis=1) for m in masks])
    assert np.array_equal(phi@phi.T, len(X)*np.eye(len(X)))
    tasks={'suma':X.sum(1),'parejas':(X[:,::2]*X[:,1::2]).sum(1),
           'producto':X.prod(1),'mezcla':X[:,0]+X[:,1]*X[:,2]+2*X[:,3:7].prod(1),
           'mayoria_estricta':(X.sum(1)>0).astype(float)}
    data={};rows=[]
    for name,y in tasks.items():
        w=(phi@y/len(y))**2/y.var();w[0]=0
        order=np.bincount(masks.sum(1),weights=w,minlength=n+1)
        assert np.isclose(order.sum(),1)
        observed=[]
        for m in masks:
            # Segundo cálculo por agrupación directa, independiente del cálculo espectral.
            ids=(X[:,m]>0)@(1 << np.arange(m.sum()))
            pred=(np.bincount(ids,weights=y)/np.bincount(ids))[ids]
            observed.append(1-((y-pred)**2).mean()/y.var())
        errors=[]
        for p in np.linspace(0,1,101):
            prob=(p**masks.sum(1))*((1-p)**(n-masks.sum(1)))
            g=order@(p**np.arange(n+1))
            h=prob@np.array(observed)
            errors.append(abs(g-h))
            rows.append([name,p,g,h])
        assert max(errors)<1.e-12
        data[name]=dict(w=order.tolist(),p80=float(order@(.8**np.arange(n+1))),desviacion_max=float(max(errors)))
    write('conservacion.csv',['tarea','probabilidad','predicho','por_enumeracion'],rows)
    return data

def main():
    pairs,groups=groups_ma()
    m=np.array([np.mean([z[2:] for z in g],axis=0) for g in groups])
    a,b,y=m.T
    assert len(pairs)==198 and sum(map(len,groups))==222 and len(set(sum(pairs,())))==72
    c=cosine(m)
    assert np.all(abs(c)<1)
    sets,edges=complete(pairs)
    geo=audit(c,sets,edges,'conjuntos_ma.csv')
    scores,pr,training,full=cross_validate(pairs,m)
    write('predicciones_ma.csv',['A','B','ensayos','IA','IB','IAB','cos','n_ajuste',*pr],
        ((p[0],p[1],' / '.join(str(x[1]) for x in groups[i]),*m[i],c[i],training[i],*[v[i] for v in pr.values()]) for i,p in enumerate(pairs)))
    test=np.array([g[0][-1]-g[1][-1] for g in groups if len(g)==2])
    s={'geometria':geo,'predicciones':scores,'parametros':full,'rango_ajuste':[int(min(training)),int(max(training))],
        'cos_medio':float(c.mean()),'angulos':np.percentile(np.degrees(np.arccos(c)),[0,50,100]).tolist(),
        'retest_rmse':float(np.sqrt(np.mean(test**2))),'debajo_max':int((y<np.maximum(a,b)).sum()),
        'debajo_min':int((y<np.minimum(a,b)).sum()),'superior_suma':int((y>a+b).sum())}
    # Repetición por separado y medición única por ingrediente como controles.
    s['sensibilidad']={}
    for v,idx in [('solo_primera',0),('solo_ultima',-1)]:
        M=np.array([g[idx][2:] for g in groups])
        s['sensibilidad'][v]=audit(cosine(M),sets,edges)
    single={}
    for (i,j),(x1,x2,_) in zip(pairs,m):
        single.setdefault(i,[]).append(x1);single.setdefault(j,[]).append(x2)
    M=np.array([[np.mean(single[i]),np.mean(single[j]),z] for (i,j),z in zip(pairs,y)])
    s['sensibilidad']['un_solo_valor_por_ingrediente']=audit(cosine(M),sets,edges)
    for p in [.5,1.5,2.]:
        u=cosine(m**p)
        s['sensibilidad']['escala_'+str(p)]={'fuera_rango':int((abs(u)>1).sum()),**audit(u,sets,edges)}
    table=read('sensores_t6.csv')
    ps=[(int(r['j']),int(r['i'])) for r in table]
    S,E=complete(ps)
    s['sensores']={}
    for name in ['c1','c2']:
        vs=np.array([float(r[name]) for r in table])
        s['sensores'][name]=audit(vs,S,E,'conjuntos_'+name+'.csv')
        # Cota generosa si 0,5 o 0,4 se publicaron con una sola cifra decimal.
        s['sensores'][name+'_cota_redondeo']=audit(vs+0.05,S,E)
    s['yan']=external(full)
    s['exacto']=exact()
    data=json.dumps(s,ensure_ascii=False,indent=2,allow_nan=False)
    (OUT/'resumen.json').write_text(data,encoding='utf-8')
    for k in ['geometria','predicciones','parametros','rango_ajuste','angulos','debajo_min','debajo_max','retest_rmse']: print(k,s[k])
    for name,g in s['sensores'].items():print(name,{k:r['imposibles'] for k,r in g.items()})
    for name,g in s['sensibilidad'].items():print(name,{k:r['imposibles'] if type(r)==dict else r for k,r in g.items()})
    print('yan',s['yan']['3y4'],s['yan']['todos'])
if __name__=='__main__':main()
