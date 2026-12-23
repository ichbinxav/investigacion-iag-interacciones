"""mide.py semilla familia metodos(L*:HSI:lex,...|compacto|anterior) [N] [k] -> una linea JSON por automata y metodo"""
import sys,json,time,pathlib
A=pathlib.Path(__file__).parent;sys.path[:0]=[str(A),str(A/'original')]
from estandar import certifica
from comun import *
import mundos,random,compact
MAX=compact.maximal
from calibra import G,optimize,learn
from original_check import check
sem,fam,mets=int(sys.argv[1]),sys.argv[2],sys.argv[3].split(',');N=int(sys.argv[4]) if len(sys.argv)>4 else 7;k=int(sys.argv[5]) if len(sys.argv)>5 else 40
for i,p in enumerate(mundos.lote(fam,sem,k)):
    n=len(p[0]);r=minimiza(p)
    if len(r)>N:continue
    q=lambda w:salida(p,w)
    for me in mets:
        t=time.process_time()
        if me.startswith('compacto'):
            az=random.Random(i);compact.maximal=(lambda w:(lambda x:(az.shuffle(x),x)[1])(MAX(w))) if me=='compacto-azar' else MAX   # ablacion: solo cambia el orden
            c,h=optimize(G,n,q,bound=N,prefix=me!='compacto-sinpref',walk=True);m=c['model'];d=dict(consultas=c['queries'],entrada=c['inputs'],salida=c['outputs'],rondas=len(c['trace']));ok=c['status']=='ready' and check(m,N,c['ids'],h)
        elif me=='anterior':
            c,h=learn(G,n,q,bound=N);m=c['model'];d=dict(consultas=c['queries'],entrada=c['input_items'],salida=c['output_items'],rondas=c['edits']);ok=c['status']=='closed'
        else:
            a,b,o,*z=me.split(':');m,d=certifica(a,b,o,n,q,N,prefijos=not z,semilla=i);ok=True
        ok=ok and equivalentes(m,p) is None and len(m)==len(r)
        print(json.dumps(dict(sem=sem,fam=fam,i=i,n=n,m=len(r),N=N,met=me,ok=int(ok),cpu=round(time.process_time()-t,3),**d)),flush=True)
