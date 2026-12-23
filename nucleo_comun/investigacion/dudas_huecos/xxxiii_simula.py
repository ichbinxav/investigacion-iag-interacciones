# Con la regla reconstruida, sortea grupos propios y compara con la tabla: descodificadores DD y SCOMP y relectura de los dudosos.
import json,math,numpy as np
from xxxiii_regla import S,T,regla,n
out={};LG=[math.lgamma(i+1) for i in range(n+1)]
def q0(P,s): # prob. de que un grupo de s contenga un cero dado y ningun positivo
    return 0. if s-1>n-1-P else math.exp(LG[n-1-P]-LG[s-1]-LG[n-P-s]-LG[n]+LG[s]+LG[n-s])
def grupos(rng,m,s):
    A=np.zeros((m,n),bool);o=rng.random((m,n)).argsort(1)[:,:s];np.put_along_axis(A,o,True,1);return A
def descod(A,x):
    y=(A&x).any(1);pd=~A[~y].any(0);B=A[y][:,pd];idx=np.flatnonzero(pd)
    d=idx[np.unique(B[B.sum(1)==1].argmax(1))] if len(B) else idx[:0]
    e=np.zeros(n,bool);e[d]=True;ddE=int((e!=x).sum());falta=~(A[y]&e).any(1)
    while falta.any():
        j=int((A[y][falta]&pd).sum(0).argmax());e[j]=True;falta=~(A[y]&e).any(1)
    return ddE,int((e!=x).sum()),len(idx)-len(d)
# cota inferior del coste esperado de grupos al azar de tamano fijo + relectura, sabiendo P y eligiendo m,s: max(m,P)+(n-P)(1-q0)^m
ms=np.arange(1,2*n+1);LB=[1.]
for P in range(1,n+1):LB.append(min(float((np.maximum(ms,P)+(n-P)*(1-q0(P,s))**ms).min()) for s in range(1,n+1)))
def principal():
    tot=np.zeros(4);reps=5
    for f,x in S.items():
        t=T[f];X=x[:len(t)*n].reshape(-1,n);cum=0;ok128=n128=sc=0;ini=0;espU=0.;red=0;lb=0.;sim=np.zeros((reps,3));zer=0;tab0=np.zeros(3)
        for i,(r,v) in enumerate(zip(t,X)):
            P=int(v.sum());m,s=regla(cum,i);cum+=P;ini+=m;lb+=LB[P];zer+=P==0
            ex=r[4]-r[1]
            if s==n:
                n128+=1;red+=m-1;e=(P,(P-1 if v[0] else P+1) if P else 0,n if P else 0);ok128+=(r[2],ex)==(e[0],e[2]);sc+=r[3]==e[1];sim+=e;tab0+=(r[2],r[3],ex)
            elif P==0:assert (r[2],r[3])==(0,0) and True;espU+=n*(1-s/n)**m;sim+= [(0,0,int((~grupos(np.random.default_rng([i,q,7]),m,s).any(0)).sum())) for q in range(reps)]
            else:
                espU+=(n-P)*(1-q0(P,s))**m
                sim+=[descod(grupos(np.random.default_rng([i,q,7]),m,s),v) for q in range(reps)]
        tab=np.array(t)[:,1:].sum(0)
        out[f]=dict(tabla=dict(iniciales=int(tab[0]),DD=int(tab[1]),SCOMP=int(tab[2]),llamadas=int(tab[3]),releidas=int(tab[3]-tab[0])),iniciales_regla=ini,simulado_DD=sim[:,0].tolist(),simulado_SCOMP=sim[:,1].tolist(),simulado_releidas=sim[:,2].tolist(),bloques_s128=n128,s128_DD_y_releidas_iguales=ok128,s128_SCOMP_desempate_primera_posicion=sc,s128_tabla=tab0.tolist(),grupos_repetidos_inutiles=red,bloques_sin_positivos=zer,cota_inferior_sabiendo_P=round(lb,1))
        print(f,json.dumps(out[f]),flush=True);json.dump(out,open('xxxiii_simula.json','w'),indent=1)
if __name__=='__main__':principal()
