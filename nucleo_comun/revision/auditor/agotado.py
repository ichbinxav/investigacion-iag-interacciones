import sys,os,random,numpy as np; sys.dont_write_bytecode=True
B=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,B); os.chdir(B)
import nucleo as N
class U(N.Adaptador):
    p=0
    def inicio(s,c): return c,0
    def acciones(s,e): return [('ver',1.0)] if e[1]<1 else []
    def aplica(s,e,a): return e[0],1
    def rasgos(s,e): return (e[1],)
    def fallo(s,e): return float(e[1]==0 and e[0]<s.p)
pol=N.Politica(tipo='regla',rasgo=0,signo=1,umbral=0.0,accion='ver')
# Ejecutor real, todo auditado: tramo bueno de L casos (riesgo real = 0,7 x prometido) y luego riesgo 27 % con 2 % prometido
for L in (0,50,500,2000,8000):
    R=[]
    for s in range(10):
        ad=U(); m=N.Ejecutor(ad,pol,.02,auditoria=1.0,semilla=s); g=random.Random(900+s); ad.p=.014
        for _ in range(L): m.caso(g.random())
        if m.alarma: continue
        w=max(m.e); ad.p=.27; k=0
        while not m.alarma and k<20000: m.caso(g.random()); k+=1
        R.append(k)
    print('auditados buenos antes',L,'-> auditados hasta avisar: mediana',np.median(R),'máx',max(R),'nunca (tope 20000):',sum(x>=20000 for x in R),'de',len(R),'| capital máximo al cambiar (última)',w,flush=True)
