import json,csv,sys,collections,statistics as st,numpy as np
d=sys.argv[1];R=np.random.default_rng(11)
def ci(x,y):
    x=np.array(x,float);y=np.array(y,float);i=R.integers(0,len(x),(3000,len(x)));v=100*(1-x[i].sum(1)/y[i].sum(1));return '%.1f [%.1f, %.1f]'%(100*(1-x.sum()/y.sum()),*np.percentile(v,[2.5,97.5]))
print('IRREVERSIBLE: ahorro de tiempo de la dominancia inversa (H70) frente a cada rival; negativo = pierde')
rows=[r for f in ['d1','d2','g1','g2'] for r in json.load(open(f'{d}/{f}.json'))]
for kind in ['random','reset','grid','grid49']:
    v=[r['m'] for r in rows if r['kind']==kind];print(kind,len(v),'mundos')
    for m in ['dominance','reverse','fcache','forward','bfs_generar','antichain_adelante','bidireccional','bidi_antichain']:
        print('  %-20s ms %.2f expansiones %.0f  dominancia vs este: %s'%(m,st.mean(x[m][0] for x in v),st.mean(x[m][1] for x in v),ci([x['dominance'][0] for x in v],[x[m][0] for x in v])))
print('RUTAS H67: modo 42 frente a rivales (30 semillas nuevas); ahorro en movimientos totales y en tiempo')
b=collections.defaultdict(list)
for r in csv.DictReader(open(f'{d}/sh_new.csv')):b[int(r['n']),int(r['mode']),int(r['seed'])].append((float(r['total']),int(r['len']),float(r['tail'])))
S=sorted({k[2] for k in b});g=lambda n,m,j:[st.median(x[j] for x in b[n,m,s]) for s in S]
for n in (7,8,9):
    for m in (0,1000,3000,362880):print(n,'42 vs',m,'movimientos',ci(g(n,42,1),g(n,m,1)),'| tiempo',ci(g(n,42,0),g(n,m,0)),'| tiempo ultimas 11',ci(g(n,42,2),g(n,m,2)))
