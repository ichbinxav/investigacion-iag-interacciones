"""Refuta 22: el enchufe hace dano fuera de su terreno? mundos con memoria y mundos ordenados sin simetria exacta. uso: tipo ini segundos"""
import sys, os, time, importlib.util, numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); s=importlib.util.spec_from_file_location('en22',os.path.join(AQ,'22_enchufe.py')); E=importlib.util.module_from_spec(s); s.loader.exec_module(E)
class W:
    tol=0; forma=dict(entrada=[(0,5,True)]*3,salida=['entero'])
    def __init__(s,t,k): r=np.random.default_rng([66,k]); s.t=t; s.p=r.permutation(3); s.c=int(r.integers(1,4)); s.y=0
    def limpio(s,u):
        a,b,c=(u[i] for i in s.p)
        if s.t=='acumula': return ((s.y+a)%7,)
        if s.t=='memoria': return (s.y//2+s.c*a,)
        if s.t=='maximo': return (max(a,b,c),)
        if s.t=='excepcion': return (a+s.c*b if c!=4 else 9-a,)
    def reset(s): s.y=0; return (0,)
    def step(s,u): o=s.limpio(u); s.y=o[0]; return o
T=[l for x in E.carga('lenguajes','LENGUAJES') for l in x]; k=int(sys.argv[2]); t=time.time(); R=[]
while time.time()-t<float(sys.argv[3]): R.append([E.examina(W(sys.argv[1],k),cl(T,semilla=k,seg=.4),n=100)['acierto'] for cl in (E.PhiCore,E.PhiSim)]); k+=1
print(sys.argv[1],'nucleo/+sim',np.mean(R,0).round(3),'n',len(R),np.round(np.array(R)[:,1]-np.array(R)[:,0],2))
