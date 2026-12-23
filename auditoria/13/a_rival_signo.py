"""A. El rival B4 de cz_h110_h120/h120_signo.py: cuanto de su clave es ya el error verdadero.
Uso: a_rival_signo.py CARPETA_H120 SALIDA"""
import sys,os,json
sal=os.path.abspath(sys.argv[2]);os.chdir(sys.argv[1]);sys.path.insert(0,os.getcwd())
from order import *
o={};N=0;E=0;porcand=np.zeros(41);tot=dict(suma=0,signo=0,suelo=0,signo_cobrado=0,exhaustivo=0,oracion_exacta=0)
for s,x in data_all().items():
    v,_=features(x);n=len(x)
    a,b,c,d=[y.reshape(n,256).astype(np.int64) for y in neighbors(x)];z=x.reshape(n,256).astype(np.int64)
    P=np.stack([np.asarray(p) for p in predict(a,b,c,d)],-1)-z[:,:,None]           # error verdadero de los 45
    A,B,C=a-z,b-z,c-z
    K=np.stack([np.asarray(p) for p in predict(A,B,C,B)],-1)                        # clave de B4
    ig=(P==K)[:,:,4:];porcand+=ig.sum((0,1));N+=ig.size;E+=ig.sum()
    suma=int(work(v,v[:,:,:4].sum(2)).sum());signo=int(work(v,np.abs(K[:,:,4:])).sum())
    suelo=int(work(v,v[:,:,4:].astype(np.int64)).sum())
    ex=n*45*256;r=dict(suma=suma,signo=signo,suelo=suelo,exhaustivo=ex)
    # elegir directamente con la clave, sin ninguna busqueda: cuantas teselas acierta
    zz=np.where(K>=0,2*K,-2*K-1);co=np.floor(np.log2(1+zz)).astype(int).sum(1)
    zz2=np.where(-K>=0,-2*K,2*K-1);co2=np.floor(np.log2(1+zz2)).astype(int).sum(1)
    best=v.sum(1).argmin(1);r['ganador_ya_en_la_clave']=float(max((co.argmin(1)==best).mean(),(co2.argmin(1)==best).mean()))
    r['clave_exacta']=float(ig.mean());o[s]=r;print(s,r,flush=True)
    for k in('suma','signo','suelo','exhaustivo'):tot[k]+=r[k]
tot={k:v for k,v in tot.items() if v}
tot['clave_exacta']=E/N;q=porcand/(N/41);tot['candidatos_con_clave_siempre_exacta']=int((q==1).sum());tot['exactitud_por_candidato']=[round(float(t),3) for t in q]
o['TOTAL']=tot;print(tot);json.dump(o,open(sal,'w'),indent=1)
