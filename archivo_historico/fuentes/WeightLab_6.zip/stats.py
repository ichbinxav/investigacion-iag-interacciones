from pathlib import Path
import numpy as np,json
out={}
def load(s):return json.loads(Path(s).read_text())
def pair(key,a,b):
 a=np.array(a);b=np.array(b)
 assert a.shape==b.shape and a.ndim==1
 idx=np.random.default_rng(20261220).integers(len(a),size=(20000,len(a)),dtype=np.int32)
 d=a-b;ci=np.percentile(np.expm1(d[idx].mean(1))*100,[2.5,97.5])
 r=dict(n=len(a),ppl=np.exp(a.mean()),ref=np.exp(b.mean()),pct=100*np.expm1(d.mean()),ci=ci.tolist(),wins=int((d<0).sum()))
 out[key]=r
 print(key,' '.join('%.3f'%v for v in [r['ppl'],r['ref'],r['pct'],*ci]))
def read(t):return np.load('py/'+t+'_hold.npy')
B=read('safe')
for f in sorted(Path('py').glob('*_hold.npy')):
 t=f.name[:-9];a=read(t)
 if t=='bridge':continue
 k=t+' vs safe'
 pair(k,a[:-512,0].reshape(-1,128).mean(1),B[:-512,0].reshape(-1,128).mean(1))
 rare=a[:-512,2]<=5
 out[k].update(rare=int(rare.sum()),rare_pct=np.expm1((a[:-512,0]-B[:-512,0])[rare].mean())*100,acc=a[:-512,1].mean())
 pair(k+' external',a[-512:,0],B[-512:,0])
 out[k+' external']['hits']=int(a[-512:,1].sum())
pair('c124 vs v4c',*[read(t)[:-512,0].reshape(-1,128).mean(1) for t in ['c124','v4c']])
ab=load('py/ablate.json')
for k in ('prior','weights','tangent'):
 pair('c124 vs '+k,ab['c124']['loss'],ab[k]['loss'])
for d,part,tags in [('big/q','test',['mix','wl4','bf16','plain','fb']),('big/q','hold',['mix','wl4','fb']),('smol/s','test',['comp','ctrl','bf16','plain','fb'])]:
 m={t:load(f'{d}/{t}_{part}.json') for t in tags}
 def samples(t):return np.array(m[t]['samples'])[:,0]
 for t in tags[:-1]:
    k=d+' '+part+' '+t+' vs fb'
    pair(k,samples(t),samples('fb'))
    out[k].update(acc=m[t]['acc'],ref_acc=m['fb']['acc'])
 pair(d+' '+part+' paired',samples(tags[0]),samples(tags[1]))
if Path('py/joint.npy').exists():
 a=np.load('py/joint.npy').mean(2)
 for j in [3,4]:
    for k in (0,1,2):pair('KV %i vs %i'%(j,k),a[j],a[k])
for t in ('mix','fp'):
 if Path('py/billion_'+t+'.json').exists() and Path('py/billion_ref.json').exists():
    pair('1B '+t+' vs ref',load('py/billion_'+t+'.json')['loss'],load('py/billion_ref.json')['loss'])
json.dump(out,open('comparaciones.json','w'),indent=2)
if Path('py/level3_confirm.npy').exists():
 for t in ['level3','c124']:
    a=np.load('py/'+t+'_confirm.npy');b=np.load('py/safe_confirm.npy')
    k=t+' repeat'
    pair(k,a[:-1024,0].reshape(-1,128).mean(1),b[:-1024,0].reshape(-1,128).mean(1))
    rare=a[:-1024,2]<=5
    out[k].update(rare=int(rare.sum()),rare_pct=np.expm1((a[:-1024,0]-b[:-1024,0])[rare].mean())*100,acc=a[:-1024,1].mean(),refacc=b[:-1024,1].mean())
    pair(k+' external',a[-1024:,0],b[-1024:,0])
    out[k+' external'].update(hits=int(a[-1024:,1].sum()),refhits=int(b[-1024:,1].sum()))
    # paired bootstrap grouped by gap for the two WikiText runs
    pair(t+' joint sections',*[np.stack((read(j)[:-512,0],np.load('py/'+j+'_confirm.npy')[:-1024,0])).reshape(2,63,128).mean((0,2)) for j in (t,'safe')])
json.dump(out,open('comparaciones.json','w'),indent=2)
if Path('py/cross_ref_mix.json').exists():
 for a,b in [('mix','ref'),('ref','mix')]:
    pair('1B body '+a+' vocabulary '+b,load('py/cross_'+a+'_'+b+'.json')['loss'],load('py/billion_ref.json')['loss'])
json.dump(out,open('comparaciones.json','w'),indent=2)
if Path('py/billion_feedback.json').exists():
 for b in ['mix','ref']:
    pair('1B feedback vs '+b,load('py/billion_feedback.json')['loss'],load('py/billion_'+b+'.json')['loss'])
json.dump(out,open('comparaciones.json','w'),indent=2)
