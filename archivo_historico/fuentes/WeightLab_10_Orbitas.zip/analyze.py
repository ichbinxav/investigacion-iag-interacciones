"""Recompute the scientific results from window and token records without model weights."""
import numpy as np, json, csv, pathlib, os
from pathlib import Path
from itertools import product
def boot(d,link=True):
 d=np.asarray(d,dtype=float);n=len(d)
 t=np.random.default_rng(20261220).integers(n,size=(20000,n))
 val=np.r_[d.mean(),np.quantile(d[t].mean(axis=1),[.025,.975])]
 if link:val=100*np.expm1(val)
 return val.tolist()
def summary(split):
 with np.load(f'score_{split}.npz') as raw:r={k:v for k,v in raw.items()}
 names=r['names'].tolist()
 L=r['loss'].reshape(len(names),8,128)
 assert L.shape==(len(names),8,128) and np.isfinite(L).all()
 losses=L.mean(2)
 with open('windows_'+split+'.csv','w') as f:
  w=csv.writer(f);w.writerow(['model','window','NLL','PPL','accuracy','KL_from_first','confidence','agreement_with_first'])
  for i,name in enumerate(names):
   for j,loss in enumerate(losses[i]):
    w.writerow([name,j,loss,np.exp(loss)]+[r[s][i].reshape(8,128)[j].mean() for s in ('acc','kl','conf','agree')])
 stats={}
 for i,name in enumerate(names):
  li=losses[i]
  d=dict(ppl=float(np.exp(li.mean())),accuracy=float(r['acc'][i].mean()),confidence=float(r['conf'][i].mean()),kl=float(r['kl'][i].mean()),agreement=float(r['agree'][i].mean()))
  for j,other in enumerate(names):
   delta=li-losses[j]
   d['vs_'+other]=dict(pct_ci=boot(delta),wins=int((delta<0).sum()),gap=float(delta.mean()))
  stats[name]=d
  print(split,name,*(round(d[k],5) for k in ('ppl','accuracy','kl')), 'vs matched',np.round(d['vs_matched']['pct_ci'],3),'vs none',np.round(d['vs_none']['pct_ci'],3))
 diag={}
 if split=='extra':
  z=dict(zip(names,losses))
  I=z['acc']-z['early']-z['late']+z['none']
  diag.update(interaction_nats=boot(I,False),interaction_percent=boot(I),negative=int((I<0).sum()),per_window=I.tolist())
  print('interaction',diag['interaction_nats'])
 else:
  # Previous run already used four subranges. Drop entire containing windows too.
  old=np.load('past12.npz')['ids']
  test=np.load('test7.npy')[:8]
  mask=np.ones((8,128),bool)
  for s in old:
   p=[(i,j) for i,t in enumerate(test) for j in range(129-24) if np.array_equal(t[j:j+25],s)]
   assert len(p)==1
   i,j=p[0];mask[i,j:j+24]=False
  assert mask.sum()==928
  diag.update(excluding96={k:float(np.exp(a[mask].mean())) for k,a in zip(names,L)},
   excluding4windows={k:float(np.exp(a[mask.all(1)].mean())) for k,a in zip(names,L)})
 return dict(models=stats,diagnostic=diag)
def analyze_layers():
 file=Path('residuals.npy')
 if not file.exists() or '--fresh' in __import__('sys').argv:
  from paths import out
  z=np.stack([np.load(out/f'stats{l}.npy') for l in range(28)])
  np.save(file,z)
 else:z=np.load(file)
 assert z.shape==(28,42,13)
 s=z.transpose(2,0,1)
 np.testing.assert_allclose(s[5],s[2]+s[3]+2*s[4],rtol=2e-6)
 eps=(s[8]-s[5]-2*s[6]-s[7])/s[8]
 print('FP32 updates: initial tolerance 3e-6 exceeded in',int((abs(eps)>3e-6).sum()),'of',eps.size,'max relative residual',abs(eps).max())
 np.testing.assert_allclose(s[8],s[5]+2*s[6]+s[7],rtol=1.e-5)

 outp={}
 with open('blocks.csv','w') as f:
  w=csv.writer(f)
  w.writerow(['variant','split','block','SSE_before','SSE_after','immediate_gain_percent','weighted_gain_percent','inherited_dot_delta','inherited_dot_correction','increment_dot_correction','post_relative_SSE','immediate_gain_from_inherited','gain_after_increment_and_scale','weighted_SSE_before','weighted_SSE_after','fp32_delta'])
  for j,name in enumerate(['none','acc','local'],1):
   for tag,select in [('cal',z[0,:,1]<6),('test',z[0,:,1]>=6)]:
    sel=(z[0,:,0]==j)&select
    a=z[:,sel,:].sum(1).T
    gain=1-a[8]/a[5];gw=1-a[11]/a[12]
    for l in range(28):
     w.writerow([name,tag,l,a[5,l],a[8,l],100*gain[l],100*gw[l],a[4,l],a[9,l],a[6,l]-a[9,l],a[8,l]/a[10,l],-2*a[9,l],-2*(a[6,l]-a[9,l])-a[7,l],a[12,l],a[11,l],a[8,l]-a[5,l]-2*a[6,l]-a[7,l]])
    outp[name+'_'+tag]=dict(negative_cross=int((a[4]<0).sum()),favorable_inherited=int((a[9]<0).sum()),favorable_increment=int((a[6]-a[9]<0).sum()),improved=int((gain>0).sum()),improved_weighted=int((gw>0).sum()),median_gain=float(np.median(gain)),median_gain_weighted=float(np.median(gw)),end_sse=float(a[8,-1]),end_relative=float(a[8,-1]/a[10,-1]),worst_weighted_block=int(gw.argmin()),best_weighted_block=int(gw.argmax()))
 for name in ['acc','local']:
  for tag in ['cal','test']:
   outp[name+'_'+tag]['final_reduction']=1-outp[name+'_'+tag]['end_sse']/outp['none_'+tag]['end_sse']
 print('acc test',outp['acc_test'])
 return outp
def checks():
 main=np.load('score_main.npz');check=np.load('score_check.npz')
 repeated={}
 for i,k in enumerate(check['names']):
  j=main['names'].tolist().index(k)
  repeated[str(k)]=dict(max_loss_diff=float(np.max(abs(main['loss'][j,:128]-check['loss'][i]))),changed=int(np.sum(main['pred'][j,:128]!=check['pred'][i])))
 old=np.load('past12.npz');new=np.load('score_past.npz')
 assert np.array_equal(new['labels'],old['ids'][:,1:].ravel())
 repeated['past']=dict(max_loss_diff=float(np.max(abs(old['nll'].ravel()-new['loss'][0]))),changed_hits=int(np.sum(old['acc'].ravel()!=new['acc'][0])),ppl=float(np.exp(new['loss'].mean())))
 print('reread',repeated)
 return repeated
if __name__=='__main__':
 report=dict(main=summary('main'),extra=summary('extra'),checks=checks(),blocks=analyze_layers())
 with open('results.json','w') as f:json.dump(report,f,indent=2,allow_nan=False)
