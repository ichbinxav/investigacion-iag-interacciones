import json,glob,numpy as np,collections as C
T=json.load(open('todo.json')); R={p[3:-6]:{tuple(x[:2]):x for x in map(json.loads,open(p))} for p in sorted(glob.glob('rp_*.jsonl'))}
rng=np.random.default_rng(4)
def ci(ks,g):
    D=np.zeros((60,2)); 
    for v,k in ks: D[v]+=(g(v,k),8)
    I=rng.integers(0,60,(20000,60)); s=D[I].sum(1); m=s[:,1]>0; q=100*s[m,0]/s[m,1]; return '%+.2f [%+.2f %+.2f]'%(100*D[:,0].sum()/D[:,1].sum(),*np.percentile(q,[2.5,97.5]))
for n,r in R.items():
    print(n,len(r))
    for F in ('F1','F8','F10','F2','F12','F4','F5',None):
        ks=[k for k,x in r.items() if F is None or x[2]==F]
        if not ks: continue
        o=lambda e,v,k: sum(t[1] for t in T[e][str(v)][k]['tareas']); pa=lambda e: 100*sum(T[e][str(v)][k]['pred_ajena'][0] for v,k in ks)/sum(T[e][str(v)][k]['pred_ajena'][2] for v,k in ks)
        N=8*len(ks); print(f"  {F}: tareas nuevo {100*sum(r[k][3] for k in ks)/N:.1f} ric {100*sum(o('ric',*k) for k in ks)/N:.1f} con {100*sum(o('con',*k) for k in ks)/N:.1f} | pred nuevo {100*sum(r[k][4][0] for k in ks)/sum(r[k][4][2] for k in ks):.1f} ric {pa('ric'):.1f} con {pa('con'):.1f} | con-nuevo {ci(ks,lambda v,k:o('con',v,k)-r[v,k][3])} | nuevo-ric {ci(ks,lambda v,k:r[v,k][3]-o('ric',v,k))} cpu {np.mean([r[k][5] for k in ks]):.1f}")
