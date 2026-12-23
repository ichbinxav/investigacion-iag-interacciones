"""Refutacion 48: alarma con semillas nuevas (900-939) y con ruido en la salida; nucleo, vigilar solo lo visto, y no vigilar."""
import os,random,importlib.util as iu
D=os.path.dirname(os.path.abspath(__file__))
s=iu.spec_from_file_location('m48',os.path.join(D,'48_comprueba.py')); M=iu.module_from_spec(s); s.loader.exec_module(M)
N=M.carga(os.path.join(D,'..','nucleo.py'),'nucleo48c')
class Pr(N.PhiCore):
    def _vigila(s,u,o):
        if s.estado=='fiable' and s.ley.p.elige(s.zs[0],u)[1]!='vista': return
        super()._vigila(u,o)
class R(M.U):
    def __init__(s,T,e,sem): super().__init__(T); s.e=e; s.r=random.Random(sem+7)
    def step(s,u):
        o=super().step(u)
        if s.r.random()<s.e: s.y=s.r.randrange(len(s.T[0])); return (s.y,)
        return o
for e in (0,.05):
    for nom,K,v in (('nucleo',N.PhiCore,True),('solo lo visto',Pr,True),('sin vigilar',N.PhiCore,False)):
        a=f=0
        for sem in range(900,940):
            r=N.examina(R(M.mundo(random.Random(sem),30,4,'pares'),e,sem),K([M.A.Vuelta()],semilla=sem,seg=.3,vigila=v),n=300); a+=r['acierto']/40; f+=bool(r['avisos'])
        print('ruido',e,nom,'falsa alarma',f,'/40 acierto %.3f'%a,flush=True)
