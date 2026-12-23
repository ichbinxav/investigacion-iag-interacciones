"""Ahorro en bits del codec, con la interpolacion original y con otra, y cual acierta un punto conocido.
Solo lee codec_contra_estandar/artefactos/analisis.json. Uso: ahorro_en_bits.py RAIZ"""
import json,sys,numpy as np
A=json.load(open(sys.argv[1]+'/codec_contra_estandar/artefactos/analisis.json')); P=A['tabla_principal']; C=A['contrastes']; l0=np.log(P['control']['ppl'])
F={f:sorted((v['bits'],np.log(v['ppl'])-l0,k) for k,v in P.items() if v['familia']==f) for f in('codec','kqeq','kquant_real')}
G=dict(lineal=lambda d:d,logaritmo=np.log)
def bits(d,pts,g):                                    # bits que da la curva pts para un dano d; None si hay que extrapolar
    for (b1,d1,_),(b2,d2,_) in zip(pts,pts[1:]):
        if d2<=d<=d1: return b1+(b2-b1)*(g(d1)-g(d))/(g(d1)-g(d2))
print('1) Punto interior quitado y predicho desde sus vecinos: error del dano, en %')
E={k:[] for k in G}
for f,pts in F.items():
    pts=[p for p in pts if p[1]>0]
    for a,m,c in zip(pts,pts[1:],pts[2:]):
        t=(m[0]-a[0])/(c[0]-a[0]); r=[]
        for n,g in G.items():
            z=g(a[1])+t*(g(c[1])-g(a[1])); z=np.exp(z) if n=='logaritmo' else z; e=100*(z/m[1]-1); E[n].append(abs(np.log(z/m[1]))); r.append(f'{n} {e:+.0f}')
        print('  ',m[2],r)
print('   error tipico (factor):',{k:round(float(np.exp(np.median(v))),2) for k,v in E.items()})
print('2) Ahorro del codec en bits por peso frente a Qx_K (Q6_K fuera: su dano es negativo)')
q=[p for p in F['kquant_real'] if p[1]>0]
for b,d,k in F['codec']: 
    ic=np.log1p(np.array(P[k]['ic_degradacion_pct'])/100)
    print('  ',k,{n:round(bits(d,q,g)-b,3) for n,g in G.items()},'con los extremos del IC del codec:',[None if bits(x,q,np.log) is None else round(bits(x,q,np.log)-b,3) for x in ic[::-1]])
print('3) Dano / error de pesos al cuadrado (si el error de pesos bastara, seria constante)')
for k,v in sorted(P.items(),key=lambda x:x[1]['bits']):
    if k!='control': print('  ',k,round(v['bits'],3),'error',round(v['error_relativo_frobenius'],4),'razon',round((np.log(v['ppl'])-l0)/v['error_relativo_frobenius']**2,2))
print('4) Coherencia: bytes, margenes e intervalos t desde media y sd guardadas')
from scipy.stats import t as T
n=A['n_ventanas']; bad=0
for k,c in C.items():
    a,b=c['control_del_contraste'],c['candidato_del_contraste']; la,lb=(A['tabla_principal'][x if x in P else 'control']['ppl'] for x in(a,b))
    h=T.ppf(1-.025/23,n-1)*c['sd_emparejada']/n**.5; m=c['media_log_ratio']; ok=abs(np.log(lb/la)-m)<1e-6 and c['ic_log'][0]<=m-h+1e-9 and c['ic_log'][1]>=m+h-1e-9; bad+=not ok
    if not ok: print('   NO CUADRA',k,np.log(lb/la),m,c['ic_log'],m-h,m+h)
print('   contrastes',len(C),'que no cuadran',bad,'| Holm no hace falta: el IC publicado contiene siempre el t corregido')
