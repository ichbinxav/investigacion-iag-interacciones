"""Segundo cruce: cifras distintivas (4 o mas digitos significativos, no potencias ni redondas) compartidas entre filas CZ, matriz y el Traspaso."""
import sys,csv,re,collections
B=sys.argv[1];D=B+'/agentes/filas_matriz'
L=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig'),delimiter=';'))
def n(t):
    s=set()
    for x in re.findall(r'\d+(?:\.\d{3})+(?:,\d+)?|\d+,\d+|\d+',t):
        d=re.sub(r'\D','',x).strip('0')
        v=float(x.replace('.','').replace(',','.'))
        if len(d)>=4 and v not in(2025,2026) and not (v==int(v) and int(v)&(int(v)-1)==0):s.add(x)
    return s
J=lambda x:' '.join(x[c] for c in('Hallazgo','Hipótesis','Comparador','Resultado','Límites'))
M=L(B+'/MATRIZ_INTERACCIONES.csv');F=L(D+'/FILAS_COGNITION_ZERO.csv');ix=collections.defaultdict(set)
for j,m in enumerate(M,2):
    for x in n(J(m)):ix[x].add(j)
out=[('fila CZ '+f['Versión'],x,sorted(ix[x])) for f in F for x in n(J(f)) if x in ix]
T=open(B+'/cognition_zero/COGNITION_ZERO_Traspaso_Maestro.md').read().split('\n')[:1928]
out+=[(f'Traspaso línea {i}',x,sorted(ix[x])) for i,l in enumerate(T,1) for x in n(l) if x in ix]
with open(D+'/CIFRAS_COMPARTIDAS.csv','w',encoding='utf-8-sig',newline='') as h:
    w=csv.writer(h,delimiter=';',lineterminator='\r\n');w.writerow(['Dónde','Cifra','Líneas de la matriz']);w.writerows([a,b,' '.join(map(str,c))] for a,b,c in out)
for o in out:print(*o)
