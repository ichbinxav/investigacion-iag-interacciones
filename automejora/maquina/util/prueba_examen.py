"pruebas del examinador: tramposa, rota, lenta, y que todas ven lo mismo"
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import numpy as np, mundos_practica as W, examinador as X; from motor import Maquina
T,L,vi=W.vida(3,4); w=T[0]
class Rota(Maquina):
    def cierra(s): raise ValueError('rota')
class Lenta(Maquina):
    def cierra(s):
        while True: pass
class Gorrona(Maquina):
    def explora(s,env):
        while env.quedan()>0: env.reset()
        env.reset()
X.TOPE=2.; m0=Maquina('memoria',1)
for C in (Rota,Lenta,Gorrona): r,m=X.mundo(C('nueva',1),w,(3,0),vive=True); print(C.__name__,r['coste'],r['obs'],r['error'][-60:].replace('\n',' '),'sigue viva:',m is not None)
X.TOPE=30.; e,_,_=X.entorno(w['mundo'],(3,0)); print('lo que ve la maquina:',[x for x in dir(e) if x[0]!='_'])
a,da,_=X.entorno(w['mundo'],(3,0)); b,db,_=X.entorno(w['mundo'],(3,0)); da(50); db(50); a.reset(); [a.step(1) for _ in range(5)]; b.reset(); [b.step(2) for _ in range(9)]; print('segundo paseo igual aunque exploren distinto:',a.reset()==b.reset())
r=X.mundo(Maquina('nueva',1),w,(3,0)); print('normal',round(r['coste']),round(r['coste_ajeno']),r['obs'],round(r['seg'],1),r['error'])
