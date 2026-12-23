"""Interacciones II, digitos: faltaba el rival de 3 bits uniformes (la mezcla 2/4 gasta 3 bits de media MAS la mascara).
Mismas 8 redes, mismas escalas FP16 y mismo reparto que digitos.py. Paso de 3 bits: el optimo gaussiano 0,586
(equivalente al 0,335 que el original usa a 4 bits), fijado sin mirar los datos; sin mascara ni calibracion.
Uso: python rival_tres_bits.py digitos.py [salida.json]   (el original se lee y se ejecuta sin su main)"""
import sys,json,tempfile
from pathlib import Path
import numpy as np
src=Path(sys.argv[1]).read_text()
g={'__name__':'digitos','__file__':str(Path(tempfile.mkdtemp())/'digitos.py')}
exec(compile(src,'digitos.py','exec'),g)
X,y,tr,cal,te=[g[k] for k in('X','y','tr','cal','te')];tags=g['tags']
L3=(np.arange(8,dtype='f')-3.5)*.586
def tres(w,b):
    s=np.sqrt((w*w).mean(1)).astype('<f2')[:,None].astype('f');z=np.divide(w,s,out=np.zeros_like(w),where=s!=0)
    return L3[np.searchsorted((L3[1:]+L3[:-1])/2,z)]*s,b.astype('<f2').astype('f')
def conjunto3(w,b,x):
    """Eleccion conjunta llevada al redondeo de cada peso: descenso por coordenadas sobre ||x(q-w)||^2,
    con amortiguacion del 1 % de la diagonal media (valor habitual en GPTQ, fijado antes de mirar la prueba)."""
    s=np.sqrt((w*w).mean(1)).astype('<f2')[:,None].astype('d');q=tres(w,b)[0].astype('d')
    H=x.T.astype('d')@x;H[np.diag_indices(len(H))]+=.01*np.trace(H)/len(H);G=(q-w)@H
    for _ in range(20):
        mov=0
        for i in range(w.shape[1]):
            t=q[:,i:i+1]-G[:,i:i+1]/H[i,i];n=s*L3[np.abs(t-s*L3).argmin(1)][:,None];d=n-q[:,i:i+1]
            G+=d*H[i];q[:,i:i+1]=n;mov+=int((d!=0).sum())
        if not mov:break
    return q.astype('f'),b.astype('<f2').astype('f')
import warnings;warnings.simplefilter('ignore')
res={t:[] for t in tags+['tres_uniforme','tres_conjunto','referencia']}
for seed in range(8):
    m=g['MLPClassifier'](hidden_layer_sizes=(128,128),activation='relu',solver='adam',batch_size=96,learning_rate_init=.002,random_state=140+seed,max_iter=55,tol=0,n_iter_no_change=100).fit(X[tr],y[tr])
    net=[(w.T.copy(),b.copy()) for w,b in zip(m.coefs_,m.intercepts_)];ref,st=g['forward'](X,net)
    rng=np.random.default_rng(20261221+seed);ch=[g['layer'](w,b,x[cal],rng) for (w,b),x in zip(net,st)]
    N={t:[(l[i][1],b.astype('<f2').astype('f')) for l,(w,b) in zip(ch,net)] for i,t in enumerate(tags)}
    N['tres_uniforme']=[tres(w,b) for w,b in net];N['tres_conjunto']=[conjunto3(w,b,x[cal]) for (w,b),x in zip(net,st)];N['referencia']=net
    for t,q in N.items():
        z,_=g['forward'](X[te],q);a,ce=g['evalnet'](z,y[te]);res[t].append([a*100,ce,((z-ref[te])**2).mean()])
by=8+sum(4*r+r*d*3//8 for d,r in [(64,128),(128,128),(128,10)])
o={t:dict(acierto=float(np.mean(v,0)[0]),ce=float(np.mean(v,0)[1]),ecm=float(np.mean(v,0)[2]),bytes={'cuatro':14000,'tres_uniforme':by,'tres_conjunto':by,'referencia':104488}.get(t,11034)) for t,v in res.items()}
c,u=np.array(res['conjunta']),np.array(res['tres_uniforme']);o['conjunta_mejor_ecm_en_semillas']=int((c[:,2]<u[:,2]).sum())
v=np.array(res['tres_conjunto']);o['tres_conjunto_mejor_que_conjunta_en_semillas']=dict(ecm=int((v[:,2]<c[:,2]).sum()),ce=int((v[:,1]<c[:,1]).sum()))
for k,v in o.items():print(k,v)
if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(o,indent=1))
