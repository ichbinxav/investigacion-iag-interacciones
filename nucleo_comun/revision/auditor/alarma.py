import sys,os,random; sys.dont_write_bytecode=True
B=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,B); os.chdir(B)
import numpy as np, nucleo as N
class U(N.Adaptador):          # un paso gratis de parar; fallo con probabilidad p exacta
    def __init__(s,p): s.p=p
    def inicio(s,c): return c,0
    def acciones(s,e): return [('ver',1.0)] if e[1]<1 else []
    def aplica(s,e,a): return e[0],1
    def rasgos(s,e): return (e[1],)
    def fallo(s,e): return float(e[1]==0 and e[0]<s.p)
pol=N.Politica(tipo='regla',rasgo=0,signo=1,umbral=0.0,accion='ver')
for riesgo,aud,n,rep in ((.05,1.0,3000,400),(.02,.05,20000,150)):
    a=0
    for s in range(rep):
        g=random.Random(10**6+s); m=N.Ejecutor(U(riesgo),pol,riesgo,auditoria=aud,semilla=s)
        for _ in range(n):
            m.caso(g.random())
            if m.alarma: a+=1; break
    print('riesgo real = prometido',riesgo,'auditoría',aud,'casos',n,'falsas alarmas',a,'de',rep,flush=True)
# potencia: riesgo real 2x, 5x
for mult in (2,5):
    t=[]
    for s in range(60):
        g=random.Random(s+77); m=N.Ejecutor(U(.02*mult),pol,.02,semilla=s); k=0
        while not m.alarma and k<20000: m.caso(g.random()); k+=1
        t.append(k)
    print('riesgo real x',mult,'casos hasta avisar: mediana',np.median(t),'p90',np.quantile(t,.9),'sin aviso en 20000:',sum(x>=20000 for x in t),flush=True)
