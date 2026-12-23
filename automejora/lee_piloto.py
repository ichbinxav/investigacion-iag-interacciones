"""Resume el ensayo con el agente real, medido como piden las reglas: la copia no aprende durante el examen, 600 predicciones por corte.
No llegar al 95 % cuenta como 960. Entre cortes se interpola en log2. Uso: lee_piloto.py CARPETA"""
import json,glob,sys,os,numpy as np
from scipy.stats import t
CO=(30,60,120,240,480); A={}
for p in glob.glob(sys.argv[1]+'/*.jsonl'):
    m,b,_=os.path.basename(p).split('_')
    for l in open(p):
        d=json.loads(l)
        for k,f in enumerate(d['mundos']): A[m,int(b),d['vida'],k]=(f['pred_bien']/f['pred_tot'],f['pred_ajena'][0]/max(1,f['pred_ajena'][2]),f['cpu_aprender']) if 'error' not in f else (0,0,0)
N={'sin':'Nueva (sin memoria)','mem':'memoria actual','ric':'rival elegido'}
W=sorted({k[2:] for k in A if all((m,b,*k[2:]) in A for m in N for b in CO)}); V=sorted({w[0] for w in W}); print(len(W),'mundos completos de',len(V),'vidas; cortes',CO)
g=lambda m,b,j: np.array([A[m,b,*w][j] for w in W])
for m in N: print(f'{N[m]:20s} acierto '+' '.join(f'{100*g(m,b,0).mean():5.1f}' for b in CO)+' | en leyes de la biblioteca '+' '.join(f'{100*g(m,b,1).mean():5.1f}' for b in CO)+' | s de calculo '+' '.join(f'{g(m,b,2).mean():.1f}' for b in CO))
def coste(m,q=.95):
    x=np.log2(CO); o=[]
    for y in np.stack([g(m,b,0) for b in CO],1):
        i=next((i for i in range(len(CO)) if y[i]>=q),None); o.append(np.log2(960) if i is None else x[0] if i==0 else x[i-1]+(q-y[i-1])/(y[i]-y[i-1])*(x[i]-x[i-1]))
    return np.array(o)
c={m:coste(m) for m in N}
for m in c: print(f'{N[m]:20s} coste hasta el 95 %: {2**c[m].mean():.0f} observaciones (media geometrica); no llega en {(c[m]>9.8).sum()} de {len(W)}')
v=np.array([w[0] for w in W])
for a,b in (('mem','sin'),('sin','ric')):
    d=(c[a]-c[b])*np.log(2); por=np.array([d[v==x].mean() for x in V]); e=por.std(ddof=1)/np.sqrt(len(V))*t.ppf(.975,len(V)-1); print(f'{N[a]} frente a {N[b]}: cuesta x{np.exp(por.mean()):.2f} [{np.exp(por.mean()-e):.2f} a {np.exp(por.mean()+e):.2f}]; desviacion del log por mundo {d.std(ddof=1):.2f}, entre vidas {por.std(ddof=1):.2f}')
