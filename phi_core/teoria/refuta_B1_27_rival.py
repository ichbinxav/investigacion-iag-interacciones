"""Refutador B1. 27: el autor no midio el lenguaje 'programas' en la bolsa. Se carga solo ese lenguaje y se audita igual (alturas 1..60).
uso: 27_rival carpeta_phi_core lenguaje montes|azar semillas..."""
import sys, os, time, importlib.util
def abre(n,r): s=importlib.util.spec_from_file_location(n,r); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
P=sys.argv[1]; N=abre('nucleo',P+'/nucleo.py'); L=abre('lenguajes_'+sys.argv[2],f'{P}/lenguajes/{sys.argv[2]}.py').LENGUAJES
class M:
    forma=dict(entrada=[(0,1,True)],salida=['entero'])
    def reset(s): s.h=0; return (1,)
    def step(s,u): s.h=s.h+1 if u[0]==0 else max(0,s.h-1); return (int(s.h==0),)
w=M()
for sem in map(int,sys.argv[4:]):
    m=N.PhiCore(L,semilla=sem,seg=1.5); m.nuevo(w.forma)
    if sys.argv[3]=='azar': m.explora(w,100)
    else:
        for k in range(1,7):
            for _ in range(3): m.E.append([(None,w.reset())]+[((u,),w.step((u,))) for u in [0]*k+[1]*k])
        m.piensa()
    p=m.predictor(); b=[]
    for h in range(1,61):
        z=p.inicia((1,))
        for _ in range(h): z=p.avanza(z,(0,),(0,))
        for i in range(1,h+5):
            o=p.predice(z,(1,)); z=p.avanza(z,(1,),o)
            if o==(1,): break
        else: i=None
        if i==h: b.append(h)
    print(sys.argv[2:4],'semilla',sem,'acierta',len(b),'de 60 |',m.estado,'|',p.texto()[:200].replace('\n',' '),m.registro[-1:],flush=True)
