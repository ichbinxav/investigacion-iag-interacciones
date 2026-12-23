"""Uso: python analiza.py CARPETA_DATOS -> tablas con intervalo 95 % por remuestreo de mundos."""
import json,csv,sys,random,statistics as st,collections,glob
W=sys.argv[1]
def ci(x,y):
    r=random.Random(20261223);n=len(x);v=[]
    for _ in range(3000):
        a=r.choices(range(n),k=n);v.append(100*(1-sum(x[i] for i in a)/sum(y[i] for i in a)))
    v.sort();return f"{100*(1-sum(x)/sum(y)):.2f} [{v[75]:.2f}, {v[2924]:.2f}] gana {sum(a<b for a,b in zip(x,y))}/{n}"
def jl(f):return [json.loads(l) for l in open(f'{W}/{f}')]
print('== E1 H65: operaciones, 40 mundos nuevos')
for n in (7,8,9):
    a=jl(f'e1_{n}.jsonl');M=['todo','todo_sr','fijo_sr','perezoso','factor']
    for m in M:print(n,m,*[f"{k}={st.mean(r[m][k] for r in a):.1f}" for k in('total','tail','len','tl','entries','chars')],'fallos',sum(r[m].get('miss',0) for r in a))
    for x,y in(('todo','fijo_sr'),('todo_sr','fijo_sr'),('todo_sr','perezoso'),('factor','todo_sr'),('factor','fijo_sr')):
        for k in('total','tail'):print('  ',n,x,'frente a',y,k,ci([r[x][k] for r in a],[r[y][k] for r in a]))
    for x,y in(('todo_sr','fijo_sr'),('factor','todo_sr'),('factor','fijo_sr')):
        g=st.mean(r[y]['total']-r[x]['total'] for r in a);l=st.mean(r[x]['len']-r[y]['len'] for r in a)
        print('  ',n,x,'pierde ante',y,'desde ejecuciones por solucion =',round(1+g/l,2) if l>0 and g>0 else (g,l))
print('== E2 H66-A: 11 ultimas, 40 mundos nuevos')
for n in (7,8,9):
    a=jl(f'e2_{n}.jsonl');print(n,'bolas iguales',sum(r['bolaIgual'] for r in a),len(a))
    for t in('learned','equal_bytes'):
        print('  ',n,t,{m:(round(st.mean(r[t][m][0] for r in a),1),round(st.mean(r[t]['ms'][m] for r in a),4)) for m in('bfs','bfs_sr','arbol','scan')})
        for y in('bfs','bfs_sr','arbol'):print('    scan frente a',y,'ops',ci([r[t]['scan'][0] for r in a],[r[t][y][0] for r in a]),'| ms',ci([r[t]['ms']['scan'] for r in a],[r[t]['ms'][y] for r in a]))
print('== E3 recompensa')
a=[r for f in sorted(glob.glob(W+'/e3*.jsonl')) for r in map(json.loads,open(f))]
if a:
    F=[r['brazos'][r['fijo']] for r in a];print('repeticiones',len(a),'fijo elegido en entreno',collections.Counter(r['fijo'] for r in a))
    print('selector (media 20 sorteos) frente a fijo',ci([st.mean(r['bandit']) for r in a],F));print('informacion completa',ci([r['full'] for r in a],F))
    print('oraculo',ci([r['orac'] for r in a],F));print('busqueda atras sin deshacer',ci([r['sr'] for r in a],F));print('la misma frente al oraculo',ci([r['sr'] for r in a],[r['orac'] for r in a]))
    print('sorteos en que el selector gana al fijo',sum(b<f for r,f in zip(a,F) for b in r['bandit']),'pierde',sum(b>f for r,f in zip(a,F) for b in r['bandit']),'de',20*len(a))
print('== E4 H66-B: microsegundos, 100 mundos nuevos (mediana de repeticiones)')
B={7:(-512,-5040,560,1494),8:(-2048,-40320,1177,4706),9:(-8192,-40320,4931,13150)}
for n in(7,8,9):
    d=collections.defaultdict(lambda:collections.defaultdict(list))
    for r in csv.DictReader(open(f'{W}/t{n}.csv')):d[int(r['mode'])][int(r['seed'])].append([float(r[k]) for k in('total','tail','len','last','miss','entries')])
    e={m:[[st.median(c) for c in zip(*v[s])] for s in sorted(v)] for m,v in d.items()}
    for m,v in e.items():print(n,m,*[f"{k}={st.mean(c):.3f}" for k,c in zip(('total','tail','len','last','miss','entries'),zip(*v))])
    for k,name in((0,'total'),(1,'final')):
        for m in(72,51,82):
            for y in(B[n][k],B[n][k+2])+((51,) if m==72 else ()):print('  ',n,name,m,'frente a',y,ci([r[k] for r in e[m]],[r[k] for r in e[y]]))
