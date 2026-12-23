"""Auditoria 09. PHI-150/153: por que la estructura se queda en 74-92 % y no sube con mas experimentos?
Sospecha: BIC compara 793 modelos como si fueran unos pocos, y asi se cuelan terminos de mas. El arreglo CONOCIDO es EBIC: sumar 2*log C(12,k).
Mismo mundo, biblioteca y rangos que phi/reconstruido/phi150_153.py (se leen de alli sus funciones, sin tocarlo). Mundos NUEVOS: semillas 5000+.
Fijado antes de ejecutar: factor 2 (gamma=1), 12 operadores, sin ajustar nada. Uso: PROG INICIO CUANTOS RUIDO"""
import sys, os
from math import comb, log
RA=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.environ['RUIDO']=sys.argv[3]
ini,n=int(sys.argv[1]),int(sys.argv[2]); ruta=RA+'/phi/reconstruido/phi150_153.py'
sys.argv=[ruta,'0','0']; g={'__file__':ruta,'__name__':'x'}; exec(open(ruta,encoding='utf8').read().split('con={};ex=[]')[0],g)
import numpy as np
mundo,observa,ajusta,V=g['mundo'],g['observa'],g['ajusta'],g['VERDAD']
eb=lambda M:min(M,key=lambda z:z[0]+2*log(comb(12,len(z[1]))))[1]
C={}
for i in range(5000+ini,5000+ini+n):
    r,w=mundo(i); X,Y,h=observa(w,300,.2,r)
    Z=[('A 300 pasos, rango pequeno',X,Y)]; X2,Y2,_=observa(w,20,2.,r,h); Z.append(('B lo mismo + 20 pasos amplios',X+X2,Y+Y2))
    for nom,a,b in Z:
        M=ajusta(a,b)
        for c,m in (('BIC',M[0][1]),('EBIC',eb(M))):
            k=C.setdefault((nom,c),[0,0,0]); k[0]+=m==V; k[1]+=set(V)<set(m); k[2]+=not set(V)<=set(m)
for (a,b),k in C.items(): print(f'ruido {g["RUIDO"]:g} mundos {ini}-{ini+n-1} | {a:30s} {b:5s} exacta {k[0]} de {n} ; con terminos de mas {k[1]} ; le falta alguno {k[2]}')
