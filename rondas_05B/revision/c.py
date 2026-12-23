import json,sys,numpy as np
W=sys.argv[1]; R=W+'/rondas_05B/'; C=W+'/compensacion_05B/'
ex=json.load(open(R+'examen.json')); E={k:np.array(v) for k,v in ex['nll'].items()}
L=lambda f:np.load(C+'resultados/sellado/%s.npy'%f)[:512].reshape(512,-1).mean(1)
by={f:json.load(open(C+'resultados/%s.json'%f))['bytes_internos'] for f in ['codec2','codec3','codecq2','codecq3','comp2','comp3','compn2','compn3']}
S={f:L(f) for f in list(by)+['orig']}
rng=np.random.default_rng(7); I=rng.integers(0,512,(5000,512))
def est(p,x,idx,mode):
    o=S['orig'][idx].mean(-1); a=S[p+'2'][idx].mean(-1)-o; b=S[p+'3'][idx].mean(-1)-o
    t=(x-by[p+'2'])/(by[p+'3']-by[p+'2'])
    return a*(b/a)**t if mode=='log' else a+(b-a)*t
full=np.arange(512); o=S['orig'].mean()
# internal bytes incl. 491520 of column scales for the arms that keep them; budget identical = 120,363,008 (rounds) / 120,492,032 (start)
for name,x in [('rounds budget',119871488+491520),('start budget',120000512+491520)]:
  print('##',name,x)
  for p in ['codec','codecq','comp','compn']:
    for m in ['log','lin']:
      d=est(p,x,full,m); r=[]
      for v in (0.1317,0.1365,0.16):
        boot=est(p,x,I,m)+v+S['orig'][I].mean(-1)-E['rondas'][I].mean(-1)
        q=np.percentile(boot,[2.5,97.5]); r.append('voc+%.3f PPL %.2f vs rounds %.1f%% [%.1f;%.1f]'%(v,np.exp(o+d+v),100*(np.exp(o+d+v-E['rondas'].mean())-1),*(100*(np.exp(q)-1))))
      print(p,m,'int damage %.4f int-only PPL %.2f |'%(d,np.exp(o+d)),' | '.join(r))
# damage allowance: how large would vocab damage have to be for comp to tie with rounds
for p,m in [('compn','log'),('compn','lin'),('comp','lin')]:
  d=est(p,120363008,full,m); print('tie vocab damage',p,m,round(E['rondas'].mean()-o-d,4))
# transfer of relative gain
v=0.1365; T={k:E[k].mean()-E['original'].mean()-v for k in E if k!='original'}
print('internal damage after removing vocab',{k:round(float(x),4) for k,x in T.items()})
d=est('compn',120363008,full,'log')
for a,b in [('partida','sencillo'),('partida','rondas'),('una_pasada_medida','rondas'),('sencillo','rondas')]:
  f=1-T[b]/T[a]; print(a,'->',b,'relative internal damage cut %.1f%%'%(100*f),'=> on compensated codec (if proportional) PPL %.2f%%'%(100*(np.exp(-f*d)-1)))
