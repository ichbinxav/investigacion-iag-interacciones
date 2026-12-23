import numpy as np,json,os
def summary(tag,a,b,acc=None):
 a=np.array(a);b=np.array(b)
 assert a.shape==b.shape
 d=a-b;idx=np.random.default_rng(20261220).integers(len(d),size=(20000,len(d)))
 print(tag,'windows',len(d),'ppl',round(np.exp(a.mean()),5),'ref',round(np.exp(b.mean()),5),'gap',round(100*np.expm1(d.mean()),4),'CI95',np.round(np.percentile(100*np.expm1(d[idx].mean(1)),[2.5,97.5]),3),'accuracy',acc)
def loss(x):return x.astype(float).reshape(-1,128).mean(1)
s=loss(np.load('safe70.npy')[0])
for tag,c in [('m3',np.load('frozen_scores.npy')[0,0]),('Fisher',np.load('frozen_scores.npy')[0,1]),('groups',np.load('holdgroup.npy')[0]),('root',np.load('holdrefined.npy')[0,1])]:summary(tag,loss(c),s)
for name in ['fresh','hold']:
 a=np.load(name+'final.npy');b=loss(a[0,0]);summary(name,b,s if name=='hold' else np.load('safefresh.npy'),a[1,0].mean())
 summary(name+' GPTQ',b,np.load('g4scores.npy' if name=='hold' else 'g4fresh.npy'))
summary('combined',np.r_[loss(np.load('holdfinal.npy')[0,0]),loss(np.load('freshfinal.npy')[0,0])],np.r_[s,np.load('safefresh.npy')])
ref=np.array(json.load(open('billion_ref.json'))['loss'][:8])
for k,r in zip(['base','sign','dist','fisher','pair','kl'],np.load('1000res.npz')['loss']):summary('1B '+k,r[3:],ref)
summary('1B output',np.load('hybrid.npy')[0,3:],ref)
summary('1B layers',json.load(open('partial.json'))['loss'],ref)
def smol(n):return np.array(json.load(open('smol/'+n+'.json'))['samples'])[:,0]
for k in ['base','fisher']:summary('Smol '+k,smol(k),smol('fb'))
size=sum(os.stat(k).st_size for k in ['70_frozen.bin','groups.fix','tokens.fix'])
print('bytes',size,'bpw',size*8/70426624)
