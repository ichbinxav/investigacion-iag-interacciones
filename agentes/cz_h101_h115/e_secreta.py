"""E. Prueba en grupo para la palabra secreta de stress.py y reparacion posterior. Uso: e_secreta.py CARPETA_H108 salida"""
import sys,json,random,itertools,statistics as st,time
sys.path.insert(0,sys.argv[1])
from memory_lab import world,oracle,certify
from revision import synthesize
from repair import perturbations
from lstar import DFA,compare
from indexed import infer
rows=[];A='abcd';M=16384
for k,N in ((9,10),(10,6)):
    for i in range(N):
        t0=time.time();seed=910400000+100*k+i;g=world(seed);r=random.Random(seed);needle=''.join(r.choices(A,k=k));g['i']=('remove',0)
        ext=dict(g,Z=('add',0));c=[0,0]
        def ask(p):
            c[0]+=1;c[1]+=len(p)
            return oracle(ext,[('Z',x) if a=='i' and x==needle else (a,x) for a,x in p])
        m,_=infer(sorted(g),ask);base=tuple(c)
        def hit(ws):
            # cinta de marcas distintas; sin disparo queda visible la marca len(ws)
            p=tuple((m['load'],str(z)) for z in range(len(ws)+3,-1,-1))+tuple(('i',w) for w in ws)
            return ask(p)!=str(len(ws))
        it=(''.join(w) for w in itertools.product(A,repeat=k));found=None
        while True:
            ws=list(itertools.islice(it,M))
            if not ws:break
            if hit(ws):
                while len(ws)>1:
                    h=ws[:len(ws)//2];ws=h if hit(h) else ws[len(ws)//2:]
                found=ws[0];break
        q=c[0]-base[0];pasos=c[1]-base[1];good=False
        if found==needle:
            demos=[tuple((r.choice(list(g)),r.choice(A)) for j in range(14)) for t in range(40)]
            key=tuple(A.index(v) for v in found);t2=synthesize(demos,ask,A,checks=perturbations(key));cc=t2['controllers']['i']
            d=DFA([[z+1 if z<k and v==found[z] else k+1 for v in A] for z in range(k+2)],[z==k for z in range(k+2)])
            good=compare(d,DFA(cc['transitions'],cc['accept']))[0] is None
        rows.append(dict(k=k,hallada=found==needle,preguntas=q,pasos=pasos,reparado=good,total_q=c[0],s=round(time.time()-t0,1)))
        print(rows[-1],flush=True)
json.dump(rows,open(sys.argv[2],'w'))
