# Que se relee en la segunda etapa: H1 solo los dudosos (candidatos - seguros) o H2 todos los candidatos. H2 obliga a releidas>=P en cada bloque.
# Ademas, esperanza exacta con H2: m+P+(n-P)(1-q0)^m, y la mejor (m,s) si se supiera P.
import json,numpy as np
from xxxiii_regla import S,T,n
from xxxiii_simula import grupos,descod,q0,LB
ms=np.arange(1,2*n+1);OR=[1.]
for P in range(1,n+1):OR.append(min(n,min(float((ms+P+(n-P)*(1-q0(P,s))**ms).min()) for s in range(1,n+1))))
out={}
for f,x in S.items():
    X=x[:len(T[f])*n].reshape(-1,n);viol=h1=0;tab=esp=var=0.;orac=0.;lb=0.;posi=segur=seg_t=0;val1=val2=0
    for i,(r,v) in enumerate(zip(T[f],X)):
        P=int(v.sum());m=r[1];s=(r[5]-r[4]+m)//m;ex=r[4]-m;p=(1-q0(P,s))**m
        viol+=ex<P;tab+=ex;esp+=P+(n-P)*p;orac+=OR[P];lb+=LB[P]
        if P and r[2]==0:posi+=1;h1+=ex==0
        if s<n:
            u=[]
            for q in range(4):
                A=grupos(np.random.default_rng([i,q,5]),m,s);u.append(int((~A[~(A&v).any(1)].any(0)).sum()))
            var+=np.var(u,ddof=1)
    out[f]=dict(bloques=len(X),releidas_tabla=int(tab),esperadas_H2=round(esp,1),z=round((tab-esp)/max(var,1e-9)**.5,2),bloques_con_releidas_menor_que_P=viol,bloques_P_positivo_y_DD_sin_error=posi,de_ellos_con_cero_releidas=h1,llamadas_mejor_ms_sabiendo_P=round(orac,1),cota_mejorada=round(lb,1))
    print(f,out[f],flush=True)
json.dump(out,open('xxxiii_segunda_etapa.json','w'),indent=1)
