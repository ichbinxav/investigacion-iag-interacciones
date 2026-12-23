import json,numpy as np,glob,os
os.chdir("/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B")
L=lambda f:np.array(json.load(open(f))['nll_ensayo'])
o=json.load(open('resultados/orig.json'));print({k:(v if not isinstance(v,(list,dict)) else len(v)) for k,v in o.items()})
W='textos_nuevos/wiki/';T='textos_nuevos/tres/'
O=np.array(o['nll_ensayo']);print('orig ppl',np.exp(O.mean()))
for f in sorted(glob.glob('resultados/*.json')):
    n=f.split('/')[-1][:-5];print('old',n,round(float(np.exp(L(f).mean())),4),round(float(L(f).mean()-O.mean()),4))
A={n:L(W+n+'.json') for n in('compn3','compn4','comps3','comps4','gptq4','gptqf4','gptq_of','awq_of')}
for n,v in A.items():print(n,len(v),round(float(np.exp(v.mean())),4),round(float(v.mean()-O.mean()),4))
S={n:L(T+n+'.json') for n in('comps3','gptqf4')}
def pr(t,a,b):
    d=a-b;se=d.std(ddof=1)/len(d)**.5;print(t,'%.2f%% se %.3f sd %.4f  CI %.2f %.2f'%(100*np.expm1(d.mean()),100*se,d.std(ddof=1),100*np.expm1(d.mean()-1.96*se),100*np.expm1(d.mean()+1.96*se)))
pr('wiki comps3/gptqf4',A['comps3'],A['gptqf4']);pr('tres comps3/gptqf4',S['comps3'],S['gptqf4']);pr('wiki comps4/gptqf4',A['comps4'],A['gptqf4']);pr('comps3/compn3',A['comps3'],A['compn3']);pr('comps3/comps4',A['comps3'],A['comps4']);pr('comps4/compn4',A['comps4'],A['compn4'])
a=np.load('ids_cal.npy');b=np.load('textos_nuevos/ids_cal.npy');n=np.load('textos_nuevos/ids_nuevos.npy');e=np.load('ids_examen.npy');print(a.shape,b.shape,n.shape,e.shape,a.dtype)
def g(x,k=24):
    return {np.asarray(r[i:i+k],'i4').tobytes() for r in x for i in range(len(r)-k+1)}
N=g(n);print('tres cal vs nuevos',len(N&g(b)),'dentro tres 0-127 vs 128-223',len(g(b[:128])&g(b[128:])),'128-159 vs 160-223',len(g(b[128:160])&g(b[160:224])))
E1,E3=json.load(open(W+'comps3.json'))['err'],json.load(open(W+'comps4.json'))['err']
r=np.array([E1[k][1]/E3[k][1] for k in E1]);print('ratio 3/4',r.min(),r.max(),[np.median(r[i:i+56]) for i in(0,56,112)])
C2=json.load(open('resultados/compn2.json'))['err'];C3=json.load(open('resultados/compn3.json'))['err'];r=np.array([C2[k][1]/C3[k][1] for k in C2]);print('ratio 2/3',r.min(),r.max(),[np.median(r[i:i+56]) for i in(0,56,112)])
print('sha same',[json.load(open('resultados/%s.json'%k))['sha_carga']==json.load(open(W+k+'.json'))['sha_carga'] for k in('compn3','compn4')])
F=json.load(open(W+'gptqf4.json'))['err'];q=np.array([E1[k][1]/F[k][1] for k in E1]);print('err comps3/gptqf4 med',np.median(q),(q<1).sum());q=np.array([E3[k][1]/F[k][1] for k in E1]);print('err comps4/gptqf4',np.median(q),q.min(),q.max())
