"""Recalcula cifras desde los JSON guardados y las separa por dominio/familia. Uso: recalcula.py CARPETA_H91_H99"""
import json,random,sys,statistics as st
D=sys.argv[1]+'/'
def boot(P,f,B=4000):
    r=random.Random(12);v=sorted(f(r.choices(P,k=len(P))) for _ in range(B));return round(f(P),2),round(v[int(.025*B)],2),round(v[int(.975*B)-1],2)
def dif(fn,a,b):
    rows=json.load(open(D+fn))['rows']
    for reg in('related','shifted','random'):
        for kind in('todo','list','bits'):
            A={(r['kind'],r['seed']):r['results'][reg] for r in rows if r['mode']==a and kind in('todo',r['kind'])}
            C={(r['kind'],r['seed']):r['results'][reg] for r in rows if r['mode']==b and kind in('todo',r['kind'])}
            P=[(A[k]['solved'],C[k]['solved'],A[k]['total']) for k in sorted(A)]
            n=sum(p[2] for p in P)
            print(fn,reg,kind,a,round(100*sum(p[0] for p in P)/n,2),b,round(100*sum(p[1] for p in P)/n,2),'dif',boot(P,lambda s:100*sum(x-y for x,y,_ in s)/sum(z for *_,z in s)))
dif('seq_final.json','invented','base');dif('seq_final.json','invented','large_cache')
dif('join_final.json','join_memory','join_base');dif('join_wide.json','wide_union','wide_cold')
d=json.load(open(D+'automata_final.json'))
base={(r['kind'],r['seed']):r['queries'] for r in d['base']}
for k in('random','modular','pattern'):
    for reg in('related','shifted'):
        a=[r for r in d['rows'] if r['kind']==k and r['regime']==reg]
        c=sum(r['cold']['queries'] for r in a);t=sum(r['transfer']['queries'] for r in a)
        print('H99',k,reg,len(a),'frio',round(c/len(a),2),'reuso',round(t/len(a),2),'ahorro %',round(100*(1-t/c),2),'aciertos',sum(r['transfer']['prior_hit'] for r in a))
W={}
for r in d['rows']:
    w=W.setdefault((r['kind'],r['seed']),[0,0]);w[0]+=r['cold']['queries'];w[1]+=r['transfer']['queries']
P=[(c,t,base[k]) for k,(c,t) in W.items()]
print('H99 total por mundo: frio 6',st.mean(p[0] for p in P),'reuso 6 + inicial',st.mean(p[1]+p[2] for p in P),'frio 6 + inicial',st.mean(p[0]+p[2] for p in P))
print(' ahorro cargando inicial solo al reuso',boot(P,lambda s:100*(1-sum(p[1]+p[2] for p in s)/sum(p[0] for p in s))),'a los dos',boot(P,lambda s:100*(1-sum(p[1]+p[2] for p in s)/sum(p[0]+p[2] for p in s))))
S=json.load(open(D+'struct_final.json'))['rows'];M={}
for r in S:
    m=M.setdefault(r['seed'],dict(lib=r['lib_bytes'],c=0,m=0));m['c']+=r['cold']['code_bytes'];m['m']+=r['memory']['code_bytes']
P=list(M.values())
print('H95 4 tareas/mundo: frio',st.mean(p['c'] for p in P),'memoria',st.mean(p['m'] for p in P),'biblioteca',st.mean(p['lib'] for p in P),'frio-(mem+bib)',boot(P,lambda s:st.mean(p['c']-p['m']-p['lib'] for p in s)))
R=[r for r in S if r['regime']=='related']
print(' solo relacionada, tareas para amortizar',st.mean(r['lib_bytes'] for r in R)/st.mean(r['cold']['code_bytes']-r['memory']['code_bytes'] for r in R))
