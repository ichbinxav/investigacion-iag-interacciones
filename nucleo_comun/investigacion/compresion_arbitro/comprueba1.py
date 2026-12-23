"""Comprobaciones del arbitro: calidad (parecidos, potencia, riesgo), bits (multiplos de 2048) y formulas."""
import sys,os,json,math,time,numpy as np
from math import comb,log
t0=time.time();I=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));R=os.path.dirname(os.path.dirname(I))
F=open('comprueba1.txt','w')
def di(*a): print(*a,flush=True);print(*a,file=F,flush=True)
sys.path.insert(0,I+'/compresion_calidad');from garantia import evalor,cp,M,U
sys.dont_write_bytecode=True
Z=np.load(R+'/wl28_salida/resultados3.npz');L=Z['idioma'];G=Z['grupo'];den=np.isin(L,['en','es','zh','ko','ar','hi'])
u=np.zeros(len(L),bool)
for l in dict.fromkeys(L): i=np.flatnonzero(L==l);u[i[np.unique(G[i],return_index=True)[1]]]=1
di('textos',len(L),'calibrados',den.sum(),'fuera',(~den).sum(),'| sin parecidos',(u&den).sum(),(u&~den).sum())
for k in('mix_337','q5im','q4im'):
    x=1e3*Z['kl_'+k].mean(1)
    di(k,'max cal',x[den].max().round(3),'max cal sin parecidos',x[den&u].max().round(3),'| fuera por encima',(x[~den]>x[den].max()).sum(),'| sin parecidos',{str(l):(int((x[(L==l)&u]>x[den&u].max()).sum()),int(((L==l)&u).sum())) for l in('fr','de','ja','ru','codigo')},'| fuera por encima de 2,01',(x[~den]>2.0101).sum(),'| media por idioma',{str(l):float(x[(L==l)&u].mean().round(2)) for l in dict.fromkeys(L)})
di('\npotencia de la regla de 169 (como mucho 1 malo) segun la proporcion real de malos')
for p in(0,.001,.0025,.005,.01,.02): 
    a=(1-p)**169+169*p*(1-p)**168;b=(1-p)**125;c=sum(comb(208,i)*p**i*(1-p)**(208-i) for i in range(3));di(p,'169/1:',round(a,3),'| los 29 a la vez:',round(a**29,3),'| 125/0:',round(b,3),'| 208/2:',round(c,3))
di('\nriesgo exacto de la prueba de la media en otras distribuciones de dos puntos, media justo M')
peor=(0,)
for lo in(0,-.005,-.02,-.05,-.2,-1):
  for hi in(.021,.03,.05,.08,.1):
    q=(M-lo)/(hi-lo)
    for n in(20,40,80,169,400,1000):
        def ap(k): return evalor(np.r_[np.full(k,hi),np.full(n-k,lo)],M)>=20
        if not ap(0): continue
        a,b=0,n
        while a<b:
            m=(a+b+1)//2
            if ap(m): a=m
            else: b=m-1
        from scipy.stats import binom
        r=float(binom.cdf(a,n,q));peor=max(peor,(r,lo,hi,n))
di('peor (riesgo, bajo, alto, n)',peor,round(time.time()-t0))
di('\nrejilla reticular con entropia ideal, tasa alta: bits hasta R(D)',{n:round(.5*math.log2(2*math.pi*math.e*g),4) for n,g in(('Z',1/12),('E8',.0716821),('Leech',.0657709))},'| ECTCQ 8 estados, 0,5 dB =',round(.5/(20*math.log10(2)),4))
# permutaciones y escalas continuas
P=14909440;di('log2 4864! =',math.lgamma(4865)/log(2),'bits/peso con signos',(math.lgamma(4865)/log(2)+4864)/P)
E=[.5*math.log2(d*4**b) for d,b in((.004494822584,4),(.004587620031,4),(.017303885892,3),(.017378618941,3))];di('distancia EXL3 emulado, suelo/sinperdida',np.round(E,4),'con escalas 4 bits',round(E[1]+.025,3),'de 4,025:',round((E[1]+.025)/4.025,4))
di('nuestro/EXL3 a igual tasa en ruido blanco 3 bits',4**(.125-.0736),'a igual tamano',4**(.25-.0986),'(medido en KL: 0,969 y 1,112)')
