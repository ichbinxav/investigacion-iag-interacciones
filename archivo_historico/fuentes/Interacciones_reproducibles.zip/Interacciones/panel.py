"""Sensibilidad a participantes. Requiere el xlsx original o --descargar."""
import sys,hashlib,io,urllib.request
import numpy as np
import pandas as pd
import json
from analisis import groups_ma,complete,OUT,write,Path
filename='data_in_brief_V2.xlsx'
def load():
    ref='dc19c60a475a5ab703bb52c7d72853245226dd6a'
    if '--descargar' in sys.argv:
        data=urllib.request.urlopen('https://raw.githubusercontent.com/pyrfume/pyrfume-data/main/ma_2021/'+filename,timeout=60).read()
    else:
        data=Path(sys.argv[1] if len(sys.argv)>1 else filename).read_bytes()
    if hashlib.sha1(('blob %s\0'%len(data)).encode()+data).hexdigest()!=ref:
        raise ValueError('El libro no coincide con la versión de referencia.')
    src=pd.read_excel(io.BytesIO(data),sheet_name=2)
    src.columns=src.columns.str.strip()
    return src.loc[src['Sub.']!=47].copy()
def stats(t):
    return [float(x) for x in np.percentile(t,[2.5,50,97.5])]
def prepare():
    raw=load()
    P,H=groups_ma()
    trial_to_pair=np.zeros((222,len(P)))
    reference=np.zeros((222,3))
    for k,g in enumerate(H):
        for _,id_,a,b,y in g:
            trial_to_pair[id_-1,k]=1/len(g)
            reference[id_-1]=[a,b,y]
    participants,idx=np.unique(raw['Sub.'],return_inverse=True)
    trials=raw['Trial'].to_numpy()-1
    s=len(participants)
    assert s==59
    x=np.zeros((s,222,4))
    a,b,y=[raw[k].to_numpy() for k in ['IA','IB','IAB']]
    swap=raw['odor A'].to_numpy()>raw['odor B'].to_numpy()
    x[idx,trials,0]=1
    x[idx,trials,1:]=np.column_stack([np.where(swap,b,a),np.where(swap,a,b),y])
    assert x[:,:,0].sum()==len(raw)
    m=x.sum(0)
    dev=float(np.max(abs(m[:,1:]/m[:,0,None]-reference)))
    assert dev<.002
    def aggregate(weights):
        t=(weights@x.reshape(s,-1)).reshape(-1,222,4)
        assert np.min(t[:,:,0])>0
        return np.stack([(t[:,:,j]/t[:,:,0])@trial_to_pair for j in [1,2,3]])
    return P,aggregate,s,dev

def panel_scores(P,xa,xb,y):
    # Se calculan las tres reglas con cada pareja y sus dos ingredientes fuera del ajuste.
    keep=np.array([[float(set(i).isdisjoint(j)) for j in P] for i in P])
    mean=(xa+xb)/2
    gap=np.abs(xa-xb)
    X=np.stack([np.ones_like(xa),mean,gap],-1)
    XX=(X[:,:,:,None]*X[:,:,None,:]).reshape(len(xa),len(P),-1)
    XY=X*y[:,:,None]
    G=np.einsum('ij,bjk->bik',keep,XX,optimize=True).reshape(len(xa),len(P),3,3)
    v=np.einsum('ij,bjk->bik',keep,XY,optimize=True)
    beta=np.linalg.solve(G,v[...,None])[...,0]
    def err(z):return np.sqrt(((y-z)**2).mean(axis=-1))
    e1=err((X*beta).sum(-1))
    e2=err(np.maximum(xa,xb))
    # La suma de errores cuadrados es convexa para este parámetro. Se usa Newton
    # en lotes para ajustar cada exclusión de los dos ingredientes por separado.
    losses=[]
    for start in range(0,len(y),20):
        sl=slice(start,start+20)
        R=xa[sl]**2+xb[sl]**2
        C=2*xa[sl]*xb[sl]
        Y=y[sl]
        c=np.full_like(Y,-.38)
        for _ in range(8):
            v=np.sqrt(R[:,None,:]+c[:,:,None]*C[:,None,:])
            dy=Y[:,None,:]/v
            d1=np.sum(keep[None,:,:]*C[:,None,:]*(1-dy),axis=2)
            d2=.5*np.sum(keep[None,:,:]*dy*(C[:,None,:]/v)**2,axis=2)
            c=np.clip(c-d1/d2,-.99999999,1.)
        assert np.max(abs(d1))<.0001
        losses.append(np.sqrt(np.mean((Y-np.sqrt(R+c*C))**2,axis=1)))
    e3=np.concatenate(losses)
    return dict(recta=stats(e1),maximo=stats(e2),angulo=stats(e3),
                diferencia=stats(e1-e2),fraccion_mejor=float((e1<e2).mean()),
                diferencia_con_angulo=stats(e1-e3),fraccion_mejor_que_angulo=float((e1<e3).mean()))
def main():
    P,aggregate,s,dev=prepare()
    rng=np.random.default_rng(20261221)
    a,b,y=aggregate(rng.multinomial(s,np.full(s,1./s),size=2000))
    c=(y*y-a*a-b*b)/(2*a*b)
    sets,edges=complete(P)
    res={'ensayos':222,'personas':s,'filas':6531,'desviacion_maxima':dev,'bootstrap':{}}
    counts=[]
    for k,I in edges.items():
        i,j=np.triu_indices(k,1)
        G=np.tile(np.eye(k),(len(c),len(I),1,1))
        G[:,:,i,j]=G[:,:,j,i]=c[:,I]
        hits=(np.linalg.eigvalsh(G)[:,:,0]<-1e-10).sum(1)
        res['bootstrap'][k]=dict(cuantiles=stats(hits),minimo=int(hits.min()),maximo=int(hits.max()))
        counts.append(hits)
    write('remuestreo.csv',['muestra','trios','cuartetos','quintetos','sextetos'],zip(range(1,2001),*counts))
    # No se mezclan las personas que califican los componentes y las que califican la mezcla.
    split=np.zeros((400,s))
    for w in split:w[rng.choice(s,s//2,replace=False)]=1
    xa,xb,_=aggregate(split)
    _,_,yy=aggregate(1-split)
    res['separacion_por_personas']=panel_scores(P,xa,xb,yy)
    result=json.dumps(res,ensure_ascii=False,indent=2)
    (OUT/'panel.json').write_text(result,encoding='utf-8')
    print(result)
if __name__=='__main__':main()
