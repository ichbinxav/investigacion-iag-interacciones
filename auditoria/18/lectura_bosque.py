"""Interacciones IV: que pixel leer despues. Reproduce 'demand' y 'reachable' y prueba una regla nueva.
La regla se elige con las 216 imagenes de calibracion y se mide despues en las 360 de prueba.
El certificado de parada es el mismo del original (vale para cualquier valor de lo no leido).
Uso: python lectura_bosque.py CARPETA_IV [salida.json]"""
import sys,json,time
from pathlib import Path
import numpy as np
p=Path(sys.argv[1])
d=np.load(p/'datos/digitos.npz');X=d['X'].astype(int);y=d['y']
ix=np.load(p/'datos/indices_digitos.npz');tr,ca,te=ix['entrenar'],ix['calibrar'],ix['prueba']
F=json.loads((p/'resultados/bosque.json').read_text());n=len(F)
# --- estadistica por nodo, solo con entrenamiento ---
off=np.cumsum([0]+[len(t) for t in F]);N=off[-1]
f=np.empty(N,int);th=np.empty(N,int);le=np.empty(N,int);ri=np.empty(N,int);cl=np.empty(N,int)
for j,t in enumerate(F):
    a=np.array(t);s=slice(off[j],off[j+1]);f[s],th[s],cl[s]=a[:,0],a[:,1],a[:,4];le[s]=a[:,2]+off[j];ri[s]=a[:,3]+off[j]
root=off[:-1]
cnt=np.zeros(N)
cur=np.tile(root,(len(tr),1))
rows=np.arange(len(tr))[:,None]
while True:
    act=f[cur]>=0
    if not act.any():break
    np.add.at(cnt,cur[act],1)
    go=np.where(X[tr][rows,np.maximum(f[cur],0)]<=th[cur],le[cur],ri[cur]);cur=np.where(act,go,cur)
np.add.at(cnt,cur.ravel(),1)
need=np.zeros((N,64));dist=np.zeros((N,10));reach=np.zeros((N,10),bool)
for v in range(N-1,-1,-1):
    if f[v]<0:dist[v,cl[v]]=1;reach[v,cl[v]]=1;continue
    a,b=le[v],ri[v];q=(cnt[a]+1)/(cnt[a]+cnt[b]+2)
    need[v]=q*need[a]+(1-q)*need[b];need[v,f[v]]=1
    dist[v]=q*dist[a]+(1-q)*dist[b];reach[v]=reach[a]|reach[b]
def certified(L,U):
    w=int(L.argmax());o=U.copy();o[w]=-1
    return w,bool(np.all(L[w]>o[:w]) and np.all(L[w]>=o[w+1:]))
def infer(x,rule,g=0.):
    known=np.zeros(64,bool);cur=root.copy();reads=0
    while True:
        while True:
            m=(f[cur]>=0)&known[np.maximum(f[cur],0)]
            if not m.any():break
            c=cur[m];cur[m]=np.where(x[f[c]]<=th[c],le[c],ri[c])
        Rr=reach[cur];single=Rr.sum(1)==1
        if rule=='demand':single=f[cur]<0
        U=Rr.sum(0) if rule!='demand' else None
        L=Rr[single].sum(0)
        if rule=='demand':U=L+(~single).sum()
        w,ok=certified(L,U)
        if ok:return w,reads
        b=cur[~single]
        if rule in('demand','reachable'):s=np.bincount(f[b],minlength=64).astype(float)
        else:
            if 'peso' in rule:
                E=dist[cur].sum(0);w=int(E.argmax());o=U.astype(float);o[w]=-1;r=int(o.argmax())
                # utilidad de resolver el arbol: sube L[w] o baja el techo del rival mas peligroso
                k=dist[b,w]+Rr[~single][:,r]*(1-dist[b,r])
            else:k=np.ones(len(b))
            s=(1-g)*np.bincount(f[b],weights=k,minlength=64)+g*(k@need[b])
        s[known]=-1;i=int(s.argmax());known[i]=True;reads+=1
def run(I,rule,g=0.):
    z=np.array([infer(X[i],rule,g) for i in I]);return z[:,0],z[:,1]
def full(I):
    v=[]
    for i in I:
        c=root.copy()
        while (f[c]>=0).any():c=np.where(f[c]>=0,np.where(X[i][np.maximum(f[c],0)]<=th[c],le[c],ri[c]),c)
        v.append(np.bincount(cl[c],minlength=10).argmax())
    return np.array(v)
if __name__=='__main__':
    t=time.time();out={'cal':{},'test':{}}
    fc,ft=full(ca),full(te);best=None
    for rule,g in [('demand',0),('reachable',0)]+[(r,g) for r in ('futuro','peso') for g in (0,.25,.5,.75,1)]:
        if rule=='futuro' and g==0:continue
        v,r=run(ca,rule,g);assert (v==fc).all();out['cal'][f'{rule}_{g}']=r.mean()
        if best is None or r.mean()<best[0]:best=(r.mean(),rule,g)
        print('cal',rule,g,round(r.mean(),3),round(time.time()-t),flush=True)
    out['elegida_en_calibracion']=best[1:]
    base=None;rng=np.random.default_rng(18)
    for rule,g in [('demand',0),('reachable',0),best[1:]]:
        v,r=run(te,rule,g);assert (v==ft).all()
        o=dict(media=float(r.mean()),min=int(r.min()),max=int(r.max()),p95=float(np.quantile(r,.95)),aciertos=int((v==y[te]).sum()))
        if rule=='reachable':base=r
        elif base is not None:
            D=r-base;b=D[rng.integers(0,len(D),(10000,len(D)))].mean(1)
            o.update(dif_vs_reachable=float(D.mean()),ic95=np.quantile(b,[.025,.975]).tolist(),menos=int((D<0).sum()),igual=int((D==0).sum()),mas=int((D>0).sum()))
        out['test'][f'{rule}_{g}']=o;print('test',rule,g,o,flush=True)
    if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(out,indent=1))
