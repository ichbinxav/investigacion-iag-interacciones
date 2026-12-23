import csv,sys,collections,statistics as st,numpy as np
d=sys.argv[1]
N=['A completa CSR','A cociente','BFS directa','compacta 3 metas','compacta a demanda','cociente rapido']
R=np.random.default_rng(7);cel=collections.defaultdict(dict)
for f in ['r0','r1','r2']:
    for r in csv.DictReader(open(f'{d}/{f}.csv')):
        if r['kind']!='kind':cel[int(r['kind']),int(r['dup']),int(r['Q'])].setdefault(int(r['modo']),{})[int(r['seed'])]=(float(r['us']),int(r['suma']))
def ci(x,y):
    i=R.integers(0,len(x),(3000,len(x)));v=100*(1-x[i].sum(1)/y[i].sum(1));return 100*(1-x.sum()/y.sum()),*np.percentile(v,[2.5,97.5])
cnt=collections.Counter()
print('mundo dup Q | medias us por modo | cociente(mejor de 2) vs mejor rival')
for k in sorted(cel):
    v={m:np.array([cel[k][m][s][0] for s in sorted(cel[k][m])]) for m in cel[k]}
    b=min([0,2,3,4],key=lambda m:v[m].mean());c5=ci(v[5],v[b]);c1=ci(v[1],v[b]);c10=ci(v[1],v[0])
    ver='GANA' if c5[1]>0 else 'PIERDE' if c5[2]<0 else 'EMPATE';ve1='GANA' if c1[1]>0 else 'PIERDE' if c1[2]<0 else 'EMPATE';cnt['rapido',ver]+=1;cnt['autor',ve1]+=1
    print(k,'|',' '.join('%.0f'%v[m].mean() if v[m].mean()>=100 else '%.1f'%v[m].mean() for m in range(6)),'| rival',N[b],'| autor %.1f [%.1f,%.1f]'%c1,ve1,'| rapido %.1f [%.1f,%.1f]'%c5,ver,'| autor vs A completa %.1f'%c10[0], '| largo medio %.2f'%(st.mean(x[1] for x in cel[k][0].values())/k[2]))
print(dict(cnt))
F=collections.defaultdict(list)
for r in csv.DictReader(open(d+'/frag.csv')):
    if r['kind']!='kind':F[int(r['kind']),int(r['dup']),int(r['m'])].append((int(r['clases_autor']),int(r['estados'])))
for k in sorted(F):print('fragilidad',k,'estados',F[k][0][1],'clases mediana',st.median(x[0] for x in F[k]),'min',min(F[k])[0],'max',max(F[k])[0])
