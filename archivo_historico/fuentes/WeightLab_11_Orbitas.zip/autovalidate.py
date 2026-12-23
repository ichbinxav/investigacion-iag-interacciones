from analyze11 import *
def chosen():
 a=json.load(open('outcomes.json'))
 pp=a['minima']['2']['point']
 x={a['pareto'][k]['index'] for k in ('lowest_nll','compromise')}|{15}
 if pp:
  j=pp['index'];x.add(j)
  if j:x.add(j-1)
 else:x.add(14)
 return sorted(x)
def confirm():
 x,refs,acc,preds=get('extra')
 labels_e=x['labels']
 r=np.load('gptq/score_extra.npz')
 assert np.array_equal(r['labels'].reshape(-1),labels_e)
 refs['GPTQ']=r['loss'].ravel()
 acc['GPTQ']=float(r['acc'].mean())
 assert np.array_equal(r['pred'].ravel()==labels_e,r['acc'].ravel())
 z=chosen();assert np.array_equal(x['candidates'],z)
 refs={'GPTQ':refs['GPTQ'],'AWQ':refs['AWQ'],'GPTQ-E8':refs['GPTQ-E8']}
 a=analyze(x['loss'].reshape(len(z),8,128).mean(-1),np.stack(list(refs.values())).reshape(-1,8,128).mean(-1),sizes()[z]*8/P,control_names=list(refs))
 # Simultaneous intervals for the actual subset, without claiming a minimum for the grid.
 out=dict(controls=a['controls'],top1=acc,best=a['best_global'],candidates=[])
 for j,i in enumerate(z):
  r=a['candidates'][j]
  v=x['loss'][j]
  assert abs(r['ppl']-np.exp(v.mean()))<1e-8
  out['candidates'].append(dict(index=i,name=labels[i],ppl=r['ppl'],top1=float(x['acc'][j].mean()),vs_all=r['vs_all'],vs_controls=r['vs_controls']))
 json.dump(out,open('confirmation.json','w'),allow_nan=False,indent=2)
 for v in out['candidates']:print(v['name'],v['ppl'],v['vs_all']['pct'],v['vs_all']['upper_pct'])
if __name__=='__main__':
 if '--choose' in sys.argv:print(*chosen())
 else:confirm()
