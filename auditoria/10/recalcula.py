"""Recalcula cifras clave de los informes cz_h74 y cz_h65_h66 desde los datos guardados.
Uso: recalcula.py CARPETA_H74_EXTRAIDA RAIZ/agentes"""
import csv,sys,json,collections,statistics as st,numpy as np
H,A=sys.argv[1:3];R=np.random.default_rng(5)
def ci(x,y,f=lambda a,b:100*(1-a/b)):
    x=np.array(x,float);y=np.array(y,float);i=R.integers(0,len(x),(4000,len(x)))
    return '%.2f [%.2f, %.2f]'%(f(x.sum(),y.sum()),*np.percentile(f(x[i].sum(1),y[i].sum(1)),[2.5,97.5]))
def carga(fn):
    b=collections.defaultdict(list)
    for r in csv.DictReader(open(fn)):b[int(r['kind']),int(r['dup']),int(r['seed']),int(r['mode'])].append((float(r['total']),float(r['tail'])))
    return {k:tuple(map(st.median,zip(*v))) for k,v in b.items()}
print('1. fastquot_final.csv (CSR): ahorro total cociente frente a cache completa')
a=carga(H+'/fastquot_final.csv')
for k in (0,1):
    for d in (4,16,64,256):
        s=sorted({x[2] for x in a if x[:2]==(k,d)});g=lambda m:[a[k,d,z,m][0] for z in s]
        print(k,d,'cociente/completa',ci(g(1),g(0)),'| cociente frente a BFS directa: veces',ci(g(1),g(2),lambda p,q:p/q))
print('2. goal_final.csv: modo 6 / BFS directa (modo 2)')
a=carga(H+'/goal_final.csv')
for k,d in sorted({x[:2] for x in a}):
    s=sorted({x[2] for x in a if x[:2]==(k,d)});g=lambda m:[a[k,d,z,m][0] for z in s];print(k,d,ci(g(6),g(2),lambda p,q:p/q))
print('3. irreversible: veces que tarda la dominancia respecto a la bidireccional')
rows=[r for f in ['d1','d2','g1','g2'] for r in json.load(open(f'{A}/cz_h74/{f}.json'))]
for k in ['random','reset','grid','grid49']:
    v=[r['m'] for r in rows if r['kind']==k];x=[z['dominance'][0] for z in v];y=[z['bidireccional'][0] for z in v]
    print(k,len(v),'suma',ci(x,y,lambda p,q:p/q),'| mediana de cocientes %.2f'%st.median(p/q for p,q in zip(x,y)),'| 3 peores mundos aportan %.0f %% del tiempo'%(100*sum(sorted(x)[-3:])/sum(x)))
g=list(csv.DictReader(open(A+'/cz_h65_h66/grupos.csv')))
print('4. grupos',len(g),'mundos',len({r['grupo'] for r in g}),'familias; producto=orden en',sum(r['orden']==r['productos72'] for r in g),'; fallos',sum(int(r['fallos72'])+int(r['fallos_todo_el_grupo']) for r in g))
print('5. calibracion H65: optimo por metodo (y si cae en el borde)')
for n in ('7','8','9','4','4b'):
    try:t=json.load(open(f'{A}/cz_h65_h66/datos/cal{n}.json'))
    except Exception:continue
    q=collections.defaultdict(dict)
    for k,v in t['R'].items():m,c=k.split(':');q[m][float(c)]=v
    for m,v in q.items():b=min(v,key=v.get);print(n,m,b,round(v[b],1),'BORDE' if b in(min(v),max(v)) else 'interior')
