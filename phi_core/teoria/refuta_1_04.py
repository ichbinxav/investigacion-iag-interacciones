"""Refutador 1, trabajo 04. Rival con el mismo calculo: fusion desde el arbol repetida con ruido y rematando desde la lista fija. Sin reescrituras."""
import os, sys, time, math, random, importlib.util, itertools, numpy as np
d=os.path.dirname(os.path.abspath(__file__))
def trae(n,f): s=importlib.util.spec_from_file_location(n,d+'/'+f); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
X=trae('x4','04_experimento.py'); F=X.F; A='abc'
src=open(d+'/04_forma.py').read(); h=src.index('def remata('); cuerpo=src[h:src.index('def firma_de(')].replace('default=None)','default=None)').replace('key=lambda x: x[0], default','key=lambda x: x[0] + TEMP[0] * RR.gauss(0, 1), default')
assert 'TEMP' in cuerpo; TEMP=[0.]; RR=random.Random(1); F.__dict__.update(TEMP=TEMP,RR=RR); exec(cuerpo.replace('def remata','def remataR'),F.__dict__)
def rival2(E,seg):
    t0=time.process_time(); I={a:i for i,a in enumerate(A)}; o=[]; k=0; arbol=F.Tabla(lambda z,u:z+u,'',E,3)
    TEMP[0]=0.; o.append(F.remataR(E,A,3,arbol))
    while time.process_time()-t0<seg: k+=1; TEMP[0]=(.5,1.,2.,4.)[k%4]; o.append(F.remataR(E,A,3,arbol))
    return max(o,key=lambda x:x[2]),k
fam,obs,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); R=[]; t=time.time()
for s in range(a,b):
    if time.time()-t>50: break
    r=np.random.default_rng([4,s,['registros','azar','grupo','ventana2','nada'].index(fam)]); T,S=X.mundo(fam,r)
    while not X.interesa(T,S): T,S=X.mundo(fam,r)
    E=[[x[:2] for x in X.paseo(T,S,r,12,.05)] for _ in range(obs//13)]; V=[X.paseo(T,S,r,25,0) for _ in range(30)]
    base=max((F.menu(E,A,3),F.fusion(E,A,3)),key=lambda x:x[2]); c=time.process_time(); f=F.forma(E,A,3); rm=F.remata(E,A,3,f[1]); seg=time.process_time()-c; todo=max((base,f,rm),key=lambda x:x[2]); r2,k=rival2(E,seg); r2=max((base,r2),key=lambda x:x[2])
    def ac(t):
        ok=0
        for e in V:
            z=t.z0
            for u,_,l in e: ok+=t.pred(z,u)==l; z=t.av(z,u)
        return ok/750
    R.append((ac(base[1]),ac(todo[1]),ac(r2[1]),seg,k,r2[2]>todo[2]+1e-6))
R=np.array(R); e=lambda x:'%.3f+-%.3f'%(x.mean(),2*x.std()/len(x)**.5); print(fam,obs,'n',len(R),'rival, con forma, rival con repeticiones, seg, reps, nota mayor sin forma',R.mean(0).round(3).tolist(),'| forma-rival',e(R[:,1]-R[:,0]),'| forma-rival repetido',e(R[:,1]-R[:,2]),flush=True)
