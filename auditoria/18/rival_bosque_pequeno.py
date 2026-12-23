"""Rival que faltaba en Interacciones IV: fijar k pixeles (importancia en entrenamiento), reentrenar el bosque con ellos
y ademas aplicarle la misma parada certificada. Uso: python rival_bosque_pequeno.py CARPETA_IV k [semillas] [--lecturas]"""
import sys,json,tempfile,shutil,subprocess
from pathlib import Path
import numpy as np
from sklearn.ensemble import RandomForestClassifier as RF
p=Path(sys.argv[1]);k=int(sys.argv[2]);S=int(sys.argv[3]) if len(sys.argv)>3 else 5
d=np.load(p/'datos/digitos.npz');X,y=d['X'],d['y'];ix=np.load(p/'datos/indices_digitos.npz');tr,ca,te=ix['entrenar'],ix['calibrar'],ix['prueba']
A=[]
for s in range(S):
    keep=np.argsort(-RF(101,random_state=500+s).fit(X[tr],y[tr]).feature_importances_)[:k] if k<64 else np.arange(64)
    m=RF(101,random_state=20261221+s).fit(X[tr][:,keep],y[tr])
    ac=[]
    for I in (ca,te):
        v=np.array([e.predict(X[I][:,keep]) for e in m.estimators_]).astype(int)
        ac.append(int((np.array([np.bincount(c,minlength=10).argmax() for c in v.T])==y[I]).sum()))
    r=[]
    if '--lecturas' in sys.argv:
        q=Path(tempfile.mkdtemp());(q/'datos').symlink_to(p/'datos');(q/'resultados').mkdir()
        F=[[[int(keep[f]) if f>=0 else -2,int(np.floor(t)),int(l),int(rr),int(a)] for f,t,l,rr,a in zip(e.tree_.feature,e.tree_.threshold,e.tree_.children_left,e.tree_.children_right,e.tree_.value[:,0].argmax(1))] for e in m.estimators_]
        (q/'resultados/bosque.json').write_text(json.dumps(F))
        old=sys.argv;sys.argv=['x',str(q)];g={'__name__':'m'};exec((Path(__file__).parent/'lectura_bosque.py').read_text(),g);sys.argv=old
        z,n=g['run'](te,'reachable');assert (z==y[te]).sum()==ac[1];r=[float(n.mean())];shutil.rmtree(q)
    A.append(ac+r)
A=np.array(A,float);print('k',k,'cal/216',A[:,0].mean(),'prueba/360',A[:,1].mean(),A[:,1].tolist(),'lecturas con parada',A[:,2].tolist() if A.shape[1]>2 else '-')
