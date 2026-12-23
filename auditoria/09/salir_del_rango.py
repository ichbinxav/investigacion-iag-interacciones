"""Auditoria 09. Pieza util 2 del informe: 'con ruido hace falta comparar con el ruido medido y salir del rango ya visto'. Nadie midio cuanto aporta cada parte.
Mundos como phi/comprobacion_final/tres_puntos.py (80 pasos, entrada en [-1,1], ruido 5 %), semillas nuevas. Se elige la mejor de tres leyes; luego 10 preguntas
de comprobacion: dentro del rango (x en [-1,1]) o fuera (x en [-4,4]). Aviso si chi2 del error de prediccion (con la incertidumbre de los coeficientes) pasa del 99 %.
Supuesto: se puede poner x donde se quiera. Fijado antes de ejecutar: 10 preguntas, rangos, umbral, 400 mundos. Ruido dado como conocido, y aparte ESTIMADO con los 80 pasos (F)."""
import numpy as np
from scipy.stats import chi2, f as Fis
np.seterr(all='ignore')
F={'seno':np.sin,'cubica':lambda x:x-x**3/6,'racional':lambda x:x/(1+x*x)}
V=dict(F,**{'FUERA tanh(2x)':lambda x:np.tanh(2*x),'FUERA |x|':np.abs,'FUERA x*cos(2x)':lambda x:x*np.cos(2*x),'FUERA sen(1,3x)':lambda x:np.sin(1.3*x)})
S=.05; N=80; K=10
def mundo(v,i):
    r=np.random.default_rng([909,i]); a,c=r.uniform(.2,.5),r.uniform(.3,.8); x=0.; X=[];Z=[]
    for _ in range(N): u=r.uniform(-1,1); z=a*x+c*V[v](x)+S*r.normal(); X.append(x);Z.append(z); x=z+u
    X,Z=np.array(X),np.array(Z); me=None
    for n,f in F.items():
        D=np.c_[X,f(X)]; w=np.linalg.lstsq(D,Z,rcond=None)[0]; s=((Z-D@w)**2).sum()
        if me is None or s<me[0]: me=(s,n,f,w,np.linalg.inv(D.T@D))
    s,n,f,w,G=me; o=[n==v, s/S**2>chi2.ppf(.99,N-2)]
    for A in (1.,4.):
        x=A*r.uniform(-1,1,K); z=a*x+c*V[v](x)+S*r.normal(size=K); D=np.c_[x,f(x)]; e=z-D@w; q=e@np.linalg.solve(np.eye(K)+D@G@D.T,e)
        o+=[q/S**2>chi2.ppf(.99,K), q/K/(s/(N-2))>Fis.ppf(.99,K,N-2)]
    return o
print('% de avisos en 400 mundos. Para las leyes de la lista se separa si la elegida es la buena')
print(f"{'':28s} sin preguntas nuevas | 10 dentro: ruido conocido, estimado | 10 fuera: conocido, estimado")
for v in V:
    R=np.array([mundo(v,i) for i in range(400)],bool)
    for nom,m in ((('elegida buena',R[:,0]),('elegida mala',~R[:,0])) if v in F else (('',~R[:,0]),)):
        if m.sum()>=20: q=100*R[m][:,1:].mean(0); print(f'{v:16s}{nom:14s} n={m.sum():3d}: {q[0]:5.1f} | {q[1]:5.1f} {q[2]:5.1f} | {q[3]:5.1f} {q[4]:5.1f}')
