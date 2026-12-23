# ¿Ordena el error de pesos a los metodos CALIBRADOS entre si? Solo lee registros guardados.
import json,itertools
R={}
for l in open('../../../compensacion_05B/fase1.jsonl'):
    d=json.loads(l)
    if 'brazo' in d: R.setdefault((d['matriz'][13:],d['b']),{})[d['brazo']]=(d['plano'],d['res'],d['bytes'])
f=open('calibrados.txt','w')
def p(*a): print(*a); print(*a,file=f,flush=True)
print(sorted({z for v in R.values() for z in v}))
CAL=lambda z:z.startswith('comp') or z.startswith('GPTQ')
PR=('comp','comp sin escala','GPTQ mse','GPTQ oficial')
for nom,fil in (('todos los calibrados',CAL),('cuatro con perplejidad medida',lambda z:z in PR)):
    ok=t=0; pares={}
    for q,v in R.items():
        for a,b in itertools.combinations([z for z in v if fil(z)],2):
            c=(v[a][0]-v[b][0])*(v[a][1]-v[b][1])>0; t+=1; ok+=c
            x=pares.setdefault((a,b),[0,0]); x[0]+=c; x[1]+=1
    p(nom,': mismo orden por error de pesos y por error ponderado en',ok,'de',t)
    if fil is not CAL:
        for k,x in pares.items(): p('  ',k,x[0],'de',x[1])
for q,v in R.items(): p(q,{z:(round(v[z][0],5),round(v[z][1],5),v[z][2]) for z in PR if z in v})
