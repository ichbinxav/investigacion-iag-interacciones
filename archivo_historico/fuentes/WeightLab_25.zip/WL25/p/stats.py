import numpy as np,json
J=np.random.default_rng(2025).integers(63,size=(10000,63))
out={}
for a,b in [('joint','plain'),('joint','negative'),('joint','safe'),('negative','safe')]:
 u,v=[np.load('score_'+n+'.npz') for n in (a,b)]
 t=u['target'];assert np.array_equal(t,v['target'])
 x=u['loss']-v['loss'];w=u['pred']==t;q=v['pred']==t
 row=dict(ppl_change=float(np.expm1(x.mean())),ci=np.expm1(x[J].mean(1)).tolist(),better_windows=int(sum(x<0)),gains=int(sum(w&~q)),losses=int(sum(q&~w)))
 row['ci']=np.quantile(row['ci'],[.025,.975]).tolist()
 out[a+'_vs_'+b]=row
print(json.dumps(out,indent=2));json.dump(out,open('stats.json','w'),indent=2)
