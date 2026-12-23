import json,numpy as np,itertools
L=14909440; H=151936*896; T=24*L+H
def ronda(m,k):                      # m: aciertos del borrador por posicion. Devuelve rondas y palabras
    i=r=0
    while i<len(m):
        a=0
        while a<k and i+a<len(m) and m[i+a]: a+=1
        i+=a+1; r+=1
    return r,len(m)
def coste(ms,k,c):
    x=[ronda(m,k) for m in ms]; r=sum(a for a,_ in x); n=sum(b for _,b in x); return r*(1+k*c)/n,(k+1)*r/n
# control: k=0 no cambia nada; borrador perfecto da (1+kc)/(k+1)
assert coste([[1]*60],0,.3)[0]==1 and abs(coste([[1]*60],5,.3)[0]-2.5/6)<1e-12
out=[]
for ref in ('16','8','4'):
    try: d=json.load(open(f'medida_{ref}.json'))
    except OSError: continue
    B=16 if ref=='16' else int(ref)+.5
    for nom,ms in d['aciertos'].items():
        c=((int(nom[5:])*L+H)/T) if nom[:5]=='capas' else (int(nom[4:])+.5)/B
        if c>=1: continue
        k=min(range(0,13),key=lambda k:coste(ms[:6],k,c)[0]); e,mac=coste(ms[6:],k,c)
        a=np.mean(sum(ms[6:],[])); por=[round(1-coste([m],k,c)[0],3) for m in ms[6:]]
        out.append(dict(ref=ref,borrador=nom,c=round(c,3),acierto=round(float(a),3),k=k,ahorro=round(1-e,3),por_peticion=por,posiciones_comprobadas_por_palabra=round(mac,2)))
for o in out: print(o)
json.dump(out,open('simulacion.json','w'),indent=0,ensure_ascii=False)
