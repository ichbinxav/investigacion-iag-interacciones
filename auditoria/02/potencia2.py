"""Potencia y trampas de REGLAS.md con los supuestos que tamano.py no prueba. Mismo modelo que tamano.py (log-costes normales, t por vidas). Uso: potencia2.py
Dispersion mundo/vida: 'media' .55/.175 (la de REGLAS), 'practica' .85/.175 (la de mundo medida en practica/v3: .62 a .90)."""
import numpy as np
from scipy.stats import t, binom
g=np.random.default_rng(202); Z=4000; D=dict(media=(.55,.175),practica=(.85,.175)); lg=lambda a:-np.log(1-a)
def bajo(d,q=.975): n=d.shape[1]; return d.mean(1)-t.ppf(q,n-1)*d.std(1,ddof=1)/n**.5
def dif(a,n,D_,comp=3,nm=12):
    "a: ahorro en log por vida (n,) -> comp matrices (Z,n) que comparten a la Inventora"
    sm,sv=D_; c=g.normal(0,sv*.5**.5,(Z,n))+g.normal(0,sm/(2*nm)**.5,(Z,n)); return [a+c+g.normal(0,sv*.5**.5,(Z,n))+g.normal(0,sm/(2*nm)**.5,(Z,n)) for _ in range(comp)]
gana=lambda d:(bajo(d)>0)&(1-np.exp(-d.mean(1))>=.10)
def welch(x,y):
    a,b=x.var(1,ddof=1)/x.shape[1],y.var(1,ddof=1)/y.shape[1]; gl=(a+b)**2/(a*a/(x.shape[1]-1)+b*b/(y.shape[1]-1)); return x.mean(1)-y.mean(1)-t.ppf(.975,gl)*(a+b)**.5>0
p=lambda x:f'{100*np.mean(x):.0f}'
print('1. PASO 1 ENTERO (tres rivales y control sin biblioteca). % que pasa segun lo que ahorre la Inventora en las vidas SIN biblioteca')
for nom,d in D.items():
    for ah in (.25,.40,.60):
        o=[]
        for s in (0,.05,.10,.15):
            for n2 in (12,24):
                X=dif(np.full(24,lg(ah)),24,d); y=dif(np.full(n2,lg(s)),n2,d,1)[0]; ok=np.all([gana(x) for x in X],0)&welch(X[0],y); o.append(f'sin={100*s:.0f}%,{n2} vidas: {p(ok)}')
        print(f'  {nom:8s} ahorro {100*ah:.0f} %: '+' | '.join(o))
print('2. PASO 2: cuatro tipos de sexto universo, 6 vidas cada uno. ACTUAL: media positiva en los 4. ENMIENDA: ademas, limite inferior del 95 % de un lado > 0 en cada tipo')
def paso2(as_,d,comp=3):
    a=np.repeat([lg(x) for x in as_],6); X=dif(a,24,d,comp); base=np.all([gana(x) for x in X],0); T=[x.reshape(Z,4,6) for x in X]
    A=base&np.all([(x.mean(2)>0).all(1) for x in T],0); E=base&np.all([(x.mean(2)-t.ppf(.95,5)*x.std(2,ddof=1)/6**.5>0).all(1) for x in T],0); return p(A),p(E)
for nom,d in D.items():
    for n_,a in (('igual 25 %',(.25,)*4),('igual 40 %',(.4,)*4),('igual 60 %',(.6,)*4),('40,40,40 y CERO',(.4,.4,.4,0)),('60,60,60 y CERO',(.6,.6,.6,0)),('60,60,60 y -10 %',(.6,.6,.6,-.1)),('media 25 %: 45,30,15,5',(.45,.30,.15,.05))):
        q=paso2(a,d); print(f'  {nom:8s} {n_:24s} actual {q[0]}  enmienda {q[1]}')
print('3. FALSAS ALARMAS en 600 mundos. ACTUAL: <=6 o no mas que la Nueva. ENMIENDA: <=6, o (no mas que la Nueva y <=12)')
for r in (.005,.01,.02,.03,.05,.10): x,y=g.binomial(600,r,200000),g.binomial(600,r,200000); print(f'  tasa verdadera de las dos {100*r:4.1f} %: actual {p((x<=6)|(x<=y))}  enmienda {p((x<=6)|((x<=y)&(x<=12)))}   (solo <=6: {p(x<=6)})')
print('4. LA INVENTORA DE OTRA VIDA: cada maquina entra como propia en una vida y como ajena en otra. Cobertura de los intervalos del 95 % con efecto cero; falso «gana» sin el minimo del 10 %')
for sq in (0,.175,.35):
    for nom2,cual in (('la siguiente vida',lambda:np.roll(np.arange(24),-1)),('una misma para todas',lambda:np.r_[np.full(23,23),0]),('4 prestadas a 6 cada una',lambda:(np.arange(24)//6*6+6)%24)):
        q=g.normal(0,sq,(Z,24)); e=q[:,cual()]-q+g.normal(0,.55*(2/24)**.5,(Z,24)); l=bajo(e); u=2*e.mean(1)-l; print(f'  calidad de maquina {sq:.3f}, {nom2:24s}: cobertura {100*np.mean((l<0)&(u>0)):.1f}, falso «gana» {100*np.mean(l>0):.1f}')
print('5. CADENA ENTERA (los tres pasos, igual ahorro frente a todos, sin contar «no se rompe»)')
for nom,d in D.items():
    for ah in (.15,.25,.40,.60):
        X=dif(np.full(24,lg(ah)),24,d); y=dif(np.zeros(12),12,d,1)[0]; a=np.mean(np.all([gana(x) for x in X],0)&welch(X[0],y)); X=dif(np.full(24,lg(ah)),24,d); b=np.mean(np.all([gana(x)&(x.reshape(Z,4,6).mean(2)>0).all(1) for x in X],0))
        x=lg(ah)+g.normal(0,d[1],(Z,24))+g.normal(0,d[0]/20**.5,(Z,24)); z=lg(.05)+g.normal(0,d[1],(Z,24))+g.normal(0,d[0]/20**.5,(Z,24)); c=np.mean((bajo(x)>0)&(bajo(x-z)>0)); print(f'  {nom:8s} ahorro {100*ah:.0f} %: paso 1 {100*a:.0f}, paso 2 {100*b:.0f}, paso 3 {100*c:.0f}, los tres {100*a*b*c:.0f}')
print('6. SUERTE AL MIRAR SEIS VECES: maquina parada en un acierto fijo; % de mundos que alguna vez marcan >=95 % (840 casillas, sin contar que van en racimo)')
for ac in (.93,.935,.94,.945): x=g.binomial(840,ac,(40000,6)); print(f'  acierto {100*ac:.1f}: una mirada {p(x[:,0]>=798)}, en 3 miradas {p((x[:,:3]>=798).any(1))}, en 6 {p((x>=798).any(1))}')
print('7. MIRADA CONFIRMADA: al marcar >=95 % se repite con otras 600 predicciones y vale la media de las dos (o las dos por separado)')
for ac in (.93,.94,.945,.955,.96,.97):
    x,y=g.binomial(840,ac,(40000,3)),g.binomial(840,ac,(40000,3)); u=x>=798; print(f'  acierto {100*ac:.1f}, tres miradas: una sola marca {p(u.any(1))}, con media de dos {p((u&(x+y>=1596)).any(1))}, las dos {p((u&(y>=798)).any(1))}')
