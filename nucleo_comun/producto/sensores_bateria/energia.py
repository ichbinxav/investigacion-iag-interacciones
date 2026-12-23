import json, math, subprocess, ctypes, os
R=[json.loads(l) for l in open('resultados.jsonl')]; T=4*5*7*86400
print('RESULTADO lecturas (suma de examen)')
S={}
for D in (10,60,300):
    q=[r for r in R if r['que']=='lecturas' and r['D']==D]; riv=sum(min(r['dos'],r['tres']) for r in q); n=sum(r['nuestra'] for r in q); f=sum(r['fijo'] for r in q)
    S[D]=(f,riv,n); print(D,'fijo',f,'rival',riv,'nuestra',n,f'frente a fijo {1-n/f:.1%}  frente a rival {1-n/riv:.1%}')
# carga (fuente: informe Dragino LSN50, DR5): reposo 8 uA; vigilancia 10 mA*1 ms/18 s; envío 19,58 mC; autodescarga 2 %/año de 4000 mAh
rep=8; vig=10000*.001/18; auto=4000*.02/8760*1000; env=19583.64
print(f'reposo {rep} vigilancia {vig:.2f} autodescarga {auto:.2f} uA')
def I(n,q,lat): return rep+vig+auto+env/lat+n*q/T
print('uA medios; q=uC por lectura (2,12 = solo chip SHT4x; 20 y 100 = supuesto con procesador)')
for q in (2.12,20,100):
    for D in S:
        for lat in (600,1200,3600):
            a,b,c=[I(n,q,lat) for n in S[D]]; print(q,D,lat//60,'min',*(f'{v:.2f}' for v in (a,b,c)),f'fijo {1-c/a:.1%} rival {1-c/b:.1%}')
print('latido: 10->20 min',f'{1-I(0,0,1200)/I(0,0,600):.1%}','10->60 min',f'{1-I(0,0,3600)/I(0,0,600):.1%}','20->60',f'{1-I(0,0,3600)/I(0,0,1200):.1%}', 'cota sin leer ni enviar frente a 20 min',f'{1-(rep+vig+auto)/I(0,0,1200):.1%}')
# C frente a la fórmula exacta
t=[math.floor(600*math.log((30-.25*k)/22)) for k in range(33)]
open('tabla.c','w').write('#include <stdint.h>\nconst uint16_t tabla[33]={'+','.join(map(str,t))+'};\n')
subprocess.run('cc -Os -c adaptador.c tabla.c && size adaptador.o tabla.o && cc -shared -o a.dylib adaptador.o tabla.o',shell=True,check=True)
L=ctypes.CDLL(os.path.abspath('a.dylib')); L.siguiente.restype=ctypes.c_uint16
phi=lambda x:0 if x>=8 else 600*math.log((30-x)/22)
d=[phi(x/100)-(L.siguiente(x,0)) for x in range(0,900)]
print('C: promesa excesiva',sum(v<-1e-9 for v in d),'de 900; pérdida máxima s',round(max(d),1),'media',round(sum(d)/900,1))
for f in ('adaptador.o','tabla.o','a.dylib'): os.remove(f)
