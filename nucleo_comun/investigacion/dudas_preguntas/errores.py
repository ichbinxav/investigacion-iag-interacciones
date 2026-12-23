# Error de pesos frente a error ponderado al añadir compensación, y cotas de Clopper-Pearson de votos. Solo lee registros guardados.
import json
from scipy.stats import beta
R={}
for l in open('../../../compensacion_05B/fase1.jsonl'):
    d=json.loads(l)
    if 'brazo' in d: R[d['matriz'][13:],d['b'],d['brazo']]=(d['plano'],d['res'])
with open('errores.txt','w') as f:
    def p(*a): print(*a); print(*a,file=f)
    for a,b in (('codec','comp'),('RTN mse','GPTQ mse')):
        n=m=0
        for (q,k,z),v in R.items():
            if z==a and (q,k,b) in R:
                w=R[q,k,b]; n+=1; m+=w[0]>v[0] and w[1]<v[1]
                p(a,'->',b,q,k,'bits | error de pesos x',round(w[0]/v[0],2),'| error ponderado reservado x',round(w[1]/v[1],2))
        p('suben los pesos y baja el ponderado:',m,'de',n)
    for k,c in ((20,'nucleo'),(33,'V1')): p('votos',c,k,'de 4855, limite 95 %:',round(100*beta.ppf(.95,k+1,4855-k),3),'%')
