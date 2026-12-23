from math import ceil,log
from scipy.stats import norm
print('Casos sin fallo por aparato: riesgo, aparatos K, conf. conjunta 95%: por aparato / total')
for e in (.01,.001):
    for K in (1,10,100):
        n=ceil(log(.05/K)/log(1-e)); print(e,K,n,n*K)
print('Meses por brazo para ver un ahorro s con variacion mensual sd (5% una cola, potencia 80%)')
z=norm.ppf(.95)+norm.ppf(.8)
for sd in (.05,.10):
    print(sd,[(s,ceil(2*(z*sd/s)**2)) for s in (.007,.02,.05,.1,.2,.5)])
print('Rebote: uso extra que anula un ahorro unitario s',[(s,round(s/(1-s),3)) for s in (.02,.1,.2,.5)])
