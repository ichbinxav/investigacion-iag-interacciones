"""Comprueba con fuerza bruta la base del certificado: sumar exp(-Lc) sobre TODAS las secuencias y de longitud n no pasa de 1,
y la probabilidad exacta de alarma con una ley del catalogo no pasa de alfa."""
import sys,os,itertools as it; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, math
from leyes import *; from metodos import *
n=int(sys.argv[1])
for sem in range(int(sys.argv[2])):
    r=np.random.default_rng([777,sem]); X=r.integers(K,size=(n,M)); V=todas(X); s=0.; peor=-1e9
    for yy in it.product(range(K),repeat=n):
        y=np.array(yy); o=m_oculta(X,y,V); L=min(m_tabla(X,y)['Lc'],o[1]['Lc'],o[2]['Lc'],o[3]['Lc']); s+=math.exp(-L); peor=max(peor,nulo_catalogo(y,V)[0]-L)
    print('n',n,'X',sem,'suma de Kraft %.3e (debe ser <=1)'%s,'evidencia maxima %.2f'%peor,flush=True)
