"""Probabilidad de que cada nivel salga bien segun el ahorro verdadero y las vidas. Supuestos: diferencias de logaritmos normales; las comparaciones de un nivel comparten a la Inventora.
Gana = media geometrica del ahorro >=10 % y extremo inferior del intervalo del 95 % (t por vidas) > 0. Dispersion mundo/vida: baja .4/.1, media .55/.175, alta .7/.25.
Segunda vida: (vivida-recien nacida) de la Inventora menos lo mismo de la Memoria, sin minimo del 10 %; la Memoria mejora un 5 %."""
import numpy as np
from scipy.stats import t
g=np.random.default_rng(5); Z=8000; DI=((.4,.1),(.55,.175),(.7,.25))
def lim(d): n=d.shape[1]; m=d.mean(1); return m,m-d.std(1,ddof=1)/np.sqrt(n)*t.ppf(.975,n-1)
def nivel(ah,n,sm,sv,comp=3,nm=12,tipos=0):
    a=-np.log(1-ah); com=g.normal(0,sv*np.sqrt(.5),(Z,n)); mia=g.normal(0,sm/np.sqrt(2*nm),(Z,n)); ok=np.ones(Z,bool)
    for _ in range(comp):
        d=a+com+mia+g.normal(0,sv*np.sqrt(.5),(Z,n))+g.normal(0,sm/np.sqrt(2*nm),(Z,n)); m,l=lim(d); ok&=(l>0)&(1-np.exp(-m)>=.10)
        if tipos: ok&=(d.reshape(Z,tipos,-1).mean(2)>0).all(1)
    return 100*ok.mean()
def segunda(ah,n,sm,sv,nm=20):
    a=-np.log(1-ah); x=a+g.normal(0,sv,(Z,n))+g.normal(0,sm/np.sqrt(nm),(Z,n)); y=(-np.log(.95) if ah else 0)+g.normal(0,sv,(Z,n))+g.normal(0,sm/np.sqrt(nm),(Z,n)); return 100*((lim(x)[1]>0)&(lim(x-y)[1]>0)).mean()
print('Probabilidad (%) de pasar, con dispersion baja / media / alta')
for n in (16,24,32):
    for ah in (0.,.10,.15,.25,.40): print(f'{n} vidas, ahorro verdadero {100*ah:2.0f} %: Cerca '+'/'.join(f'{nivel(ah,n,*d):.0f}' for d in DI)+' | Sexto (4 tipos) '+'/'.join(f'{nivel(ah,n,*d,tipos=4):.0f}' for d in DI)+' | Segunda vida '+'/'.join(f'{segunda(ah,n,*d):.0f}' for d in DI))
def welch(ah,n1,n2,sm,sv,nm=12):
    f=lambda a,n: a+g.normal(0,sv,(Z,n))+g.normal(0,sm/np.sqrt(nm),(Z,n)); x,y=f(-np.log(1-ah),n1),f(0,n2); a,b=x.var(1,ddof=1)/n1,y.var(1,ddof=1)/n2
    return 100*(x.mean(1)-y.mean(1)-np.sqrt(a+b)*t.ppf(.975,(a+b)**2/(a*a/(n1-1)+b*b/(n2-1)))>0).mean()
print('Control sin biblioteca (24 vidas con, 12 sin): '+' | '.join(f'ahorro {100*ah:.0f} %: '+'/'.join(f'{welch(ah,24,12,*d):.0f}' for d in DI) for ah in (0.,.15,.25,.40)))
