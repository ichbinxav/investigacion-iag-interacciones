# DESPUÉS de ver el resultado: busca causas. No cambia el veredicto del criterio previo.
import contextlib,io,json,numpy as np
with contextlib.redirect_stdout(io.StringIO()): import analisis as a
from scipy.stats import spearmanr
from prueba import XD,yD,C,NT,NV,NX
v,t=a.v,a.t; N=len(v)
cos=[]
for s in range(N):       # repite solo los sorteos, para saber qué configuraciones bajaban el paso
    r=np.random.default_rng(s); K=5; c=r.choice(10,K,replace=False); i=np.flatnonzero(np.isin(yD,c)); i=r.permutation(i)[:NT+NV+NX]
    r.normal(0,.35,(len(i),64)); m=r.random(NT)<.1; r.integers(0,K,m.sum()); r.uniform(-3,.5,C); r.choice([0,.9],C); r.uniform(-5,-1.5,C); cos.append(r.random(C)<.5)
rk={}
for nom in('todas','paso fijo','paso decreciente'):
    rk[nom]=[round(float(np.nanmean([spearmanr(x[j][q],x[3][q])[0] for x,z in zip(v,cos) for q in [np.ones(C,bool) if nom=='todas' else (z if 'dec' in nom else ~z)]])),3) for j in range(3)]
sal={'correlacion_orden_epocas_1_3_9_con_27':rk}
# suelo de ruido: la elegida por la referencia frente a la mejor en prueba, y la segunda en validación
f1=np.array([y.max()-y[x[3].argmax()] for x,y in zip(v,t)]); f2=np.array([y[x[3].argmax()]-y[np.argsort(-x[3])[1]] for x,y in zip(v,t)])
sal['referencia_a_mas_de_2pts_de_la_mejor']=int((f1>.02+1e-9).sum()); sal['segunda_en_validacion_falla']=int((f2>.02+1e-9).sum()); sal['segunda_perdida_media_pts']=round(100*float(f2.mean()),2); sal['N']=N
for nom,F in(('A',a.A),('B',a.B)):
    o=[]
    for k,r in F.items():
        f,c=a.mide(r,v,t); o.append((round(float(c.mean()/a.R0),3),round(100*float(f.mean()),2),int((f>.02+1e-9).sum()),k))
    o.sort(); fr=[]
    for x in o:
        if not fr or x[1]<fr[-1][1]: fr.append(x)
    sal['frontera_'+nom]=fr
sal['azar_todas']={q:(round(q/C,3),round(100*float(np.mean([b[x[3].argmax()]-b[:q][x[3,:q].argmax()] for x,b in zip(v,t)])),2)) for q in(3,5,6,9,12)}
json.dump(sal,open('exploratorio.json','w'),ensure_ascii=False,indent=1);print(json.dumps(sal,ensure_ascii=False))
