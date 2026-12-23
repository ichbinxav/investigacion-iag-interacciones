import json,csv,numpy as np,math
R='../../'; g=np.random.default_rng(31)
T=json.load(open(R+'exl3_05B/textos.json')); 
for b in(3,4):
    a,c=[np.load(R+f'exl3_05B/resultados/sellado/{k}{b}.npy')[0] for k in('comps','exl3_')]
    I=[np.array([i for i,t in enumerate(T) if t['parte']=='examen' and t['idioma']==l]) for l in('en','es','zh')]
    r=np.mean([a[i].mean() for i in I])/np.mean([c[i].mean() for i in I]); B=[]
    for _ in range(5000):
        J=[g.choice(i,len(i)) for i in I]; B.append(np.mean([a[j].mean() for j in J])/np.mean([c[j].mean() for j in J]))
    print('EXL3',b,round(r,3),np.percentile(B,[2.5,97.5]).round(3))
H='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/history_sources/'
w=list(csv.DictReader(open(H+'WeightLab_12_Orbitas/windows12.csv'))); rk=lambda v:np.argsort(np.argsort(v))
err=dict(P=3067505698,S=3068685579,G=3101941306,C=3158017973,F=3336898360)
for s in(['main'],['extra'],['main','extra']):
    L={v:np.array([float(x[v]) for x in w if x['sample'] in s]) for v in list(err)+['GPTQ']}; a,b=rk([err[k] for k in err]),rk([L[k].mean() for k in err])
    d=L['F']-L['GPTQ']; bo=d[g.integers(0,len(d),(20000,len(d)))].mean(1); print('O12',s,'rho',round(np.corrcoef(a,b)[0,1],2),'F/GPTQ %',round(100*math.expm1(d.mean()),2),(100*np.expm1(np.percentile(bo,[2.5,97.5]))).round(2),len(d))
G=list(csv.DictReader(open(H+'WeightLab_11_Orbitas/grid.csv'))); print('O11',[(x['budget'],x['bpw'][:6],x['PPL'][:6],x['pct_vs_GPTQ'][:5]) for x in G if 2.55<float(x['bpw'])<3.483])
# caso 2583: cuanto da el codec y cuanto un bit
q2,c2,q3=83.630,39.360,30.283; print('2 bits, mejor codec: ln',round(math.log(q2/c2),3),'| mismo codec con 1 bit mas: ln',round(math.log(q2/q3),3), '| queda a 2 bits con el mejor codec', round(39.36/24.388-1,3))
print('McNemar 25/14, 32/15, 4/0', *[round(min(1,2*sum(math.comb(n,k) for k in range(m+1))/2**n),4) for m,n in((14,39),(15,47),(0,4))])
print('10,96/14,72',10.954/14.723)
