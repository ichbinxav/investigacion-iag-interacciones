"""Pasos entre falsas alarmas con ruido normal y ley conocida: formula de Siegmund para CUSUM (k=0,5, dos lados) y simulacion corta. Comprueba la tabla de dinamica."""
import numpy as np, math
from scipy.stats import norm
for h in (5,8):
    b=h+1.166; a=(math.exp(b)-b-1)/.5/2; print(f"CUSUM h={h}: una cada {a:.0f} pasos; pasa 400 sin alarma el {100*math.exp(-400/a):.0f} %")
for z in (3,4): p=2*norm.sf(z); print(f"{z} sigmas: una cada {1/p:.0f} pasos; pasa 400 sin alarma el {100*(1-p)**400:.0f} %")
g=np.random.default_rng(0); M=20000; a=b=np.zeros(M); v5=np.ones(M,bool); v8=np.ones(M,bool)
for t in range(400):
    z=g.normal(size=M); a=np.maximum(0,a+z-.5); b=np.maximum(0,b-z-.5); m=np.maximum(a,b); v5&=m<=5; v8&=m<=8
print(f"simulado, 20.000 pruebas de 400 pasos sin alarma: h=5 {100*v5.mean():.1f} %, h=8 {100*v8.mean():.1f} %")
