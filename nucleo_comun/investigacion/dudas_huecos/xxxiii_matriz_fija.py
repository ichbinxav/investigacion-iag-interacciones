# 1) Si los grupos se sortearan de nuevo en cada bloque, bloques sin positivos con iguales (m,s) dejarian numeros distintos de posiciones sin cubrir.
# 2) Totales de la tabla completa y ahorro de quitar grupos repetidos.
import collections,math
from xxxiii_regla import S,T,regla,n
g=collections.defaultdict(list)
for f,x in S.items():
    X=x[:len(T[f])*n].reshape(-1,n)
    for r,v in zip(T[f],X):
        s=(r[5]-r[4]+r[1])//r[1]
        if not v.any() and s<n:g[r[1],s].append((f,r[4]-r[1]))
rep={k:v for k,v in g.items() if len(v)>1}
print('parejas (m,s) repetidas',len(rep),'bloques',sum(map(len,rep.values())),'con un unico valor',sum(len({u for _,u in v})==1 for v in rep.values()),'entre fuentes distintas',sum(len({a for a,_ in v})>1 for v in rep.values()),'de ellas con un unico valor',sum(len({a for a,_ in v})>1 and len({u for _,u in v})==1 for v in rep.values()))
esp=lambda m,s:n*(1-s/n)**m
print('con esperanza >1:',[(k,round(esp(*k),2),collections.Counter(u for _,u in v).most_common(6)) for k,v in sorted(rep.items()) if esp(*k)>1.0][:12])
al=[r for t in T.values() for r in t];I=sum(r[1] for r in al);C=sum(r[4] for r in al)
R=sum(r[1]-1 for r in al if r[5]-r[4]+r[1]==n*r[1]);b=sum(r[5]-r[4]+r[1]==n*r[1] for r in al)
print('bloques',len(al),'iniciales',I,'llamadas',C,'releidas',C-I,'bloques con grupos de 128',b,'llamadas repetidas',R,round(100*R/C,2),'%; frente a 59.975:',round(C/59975,3),'iniciales solas',round(I/59975,3))
print('DD sin error',sum(r[2]==0 for r in al),'SCOMP sin error',sum(r[3]==0 for r in al),'primer bloque de cada fuente (m,s,errores,llamadas)',{f:(t[0][1:]) for f,t in T.items()})
# regla sin conocer positivos: s debe salir de k y m de k, con k=(1+c)/(1+t), c entero no decreciente
mal=0
for f,t in T.items():
    c=0
    for i,r in enumerate(t):
        s=(r[5]-r[4]+r[1])//r[1];cc=c
        while cc<=n*(i+1) and regla(cc,i)!=(r[1],s):cc+=1
        if cc>n*(i+1):mal+=1
        else:c=cc
print('bloques de las 14 fuentes incompatibles con la regla para todo recuento no decreciente',mal)
