"""Comprueba que la matriz conserva lo antiguo, no duplica y coincide en sus tres formatos. Uso: python -I comprobar_matriz.py CARPETA_RAIZ"""
import csv,json,sys,re,collections
R=sys.argv[1];P=f'{R}/agentes/filas_matriz/matriz_anterior'
L=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig',newline=''),delimiter=';'))
v=open(f'{P}/MATRIZ_INTERACCIONES.csv','rb').read();n=open(f'{R}/MATRIZ_INTERACCIONES.csv','rb').read()
print('CSV antiguo intacto al principio:',n.startswith(v))
F=L(f'{R}/MATRIZ_INTERACCIONES.csv');A=L(f'{P}/MATRIZ_INTERACCIONES.csv');C=F[338:]
print('filas',len(F),'columnas vacias o de mas:',sum(None in x or None in x.values() for x in F),'| primeras 338 iguales:',F[:338]==A)
k=[(x['Versión'],x['Hallazgo']) for x in F];print('repetidas:',len(k)-len(set(k)),'| todas las nuevas con CZ:',all(x['Versión'].startswith('CZ ') for x in C) and not any(x['Versión'].startswith('CZ ') for x in A))
j=json.load(open(f'{R}/MATRIZ_INTERACCIONES.json',encoding='utf-8'));ja=json.load(open(f'{P}/MATRIZ_INTERACCIONES.json',encoding='utf-8'))
print('JSON antiguo igual:',j['filas'][:338]==ja['filas'] and j['cruce']==ja['cruce'],'| JSON = CSV:',all(a['version']==b['Versión'] and a['resultado']==b['Resultado'] and a['signo']==b['Signo'] and a['estado']==b['Estado'] and a['limites']==b['Límites'] and ' | '.join(a['archivos'])==b['Archivos'] for a,b in zip(j['filas'][338:],C)))
t=open(f'{R}/MATRIZ_INTERACCIONES.md',encoding='utf-8').read();s=t[t.index('## Cognition Zero (H1'):t.index('## Primer experimento decisivo')]
f=[l for l in s.split('\n') if l.startswith('| CZ ')];print('filas en el texto',len(f),'mal cortadas',sum(len(re.split(r'(?<!\\)\|',l))!=8 for l in f))
ta=open(f'{P}/MATRIZ_INTERACCIONES.md',encoding='utf-8').read();falta=[l for l in ta.split('\n') if l and l not in t];print('lineas antiguas que ya no estan:',[x[:60] for x in falta])
print('casillas permitidas:',{q:sorted({x[q] for x in F}) for q in('Estado','Signo')})
