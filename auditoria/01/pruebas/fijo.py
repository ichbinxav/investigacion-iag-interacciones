import sys; exec(open(sys.argv[1]+'/punt.py').read().split("rd=lambda")[0])
rd=lambda f:[w for l in open(f'{T}/{f}.jsonl') for w in json.loads(l)['W']]
c,r=rd('cat'),rd('raras'); C=np.array([punt(w)[0] for w in c]); P=[punt(w) for w in r]; R=np.array([p[0] for p in P]); ok=np.array([p[1] in w['aj'] for p,w in zip(P,r)]); e=np.array([w['eps'] for w in r]); ec=np.array([w['eps'] for w in c])
O=np.array([max(x[4] for x in w['o']) for w in r])>3; OC=np.array([max(x[4] for x in w['o']) for w in c])>3
from scipy.stats import beta
print('mundos catalogo',len(c),'raras',len(r),'max catalogo',np.sort(C)[-5:].round(2))
for n,a,f in [('original',O,OC)]+[(f'nueva umbral {u}',(R>u)|O,(C>u)|OC) for u in (6.5,5)]: print(n,'raras',a.sum(),'por ruido',{x:f'{(a&(e==x)).sum()}/{(e==x).sum()}' for x in (0,.05,.1,.15)},'falsas',f.sum(),'limite sup 95%% unilateral %.2f%%'%(100*beta.ppf(.95,f.sum()+1,len(c)-f.sum())))
a=(R>6.5); print('accion correcta entre las nuevas',(a&ok).sum(),'de',a.sum())
