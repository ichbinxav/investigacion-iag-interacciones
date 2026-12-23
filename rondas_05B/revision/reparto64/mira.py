import json,numpy as np,sys
B='/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/'
C=B+'compensacion_05B/'
J={k:json.load(open(C+p)) for k,p in dict(n2='resultados/compn2.json',n3='resultados/compn3.json',n4='resultados/compn4.json',orig='resultados/orig.json',s3='textos_nuevos/wiki/comps3.json',s4='textos_nuevos/wiki/comps4.json',w3='textos_nuevos/wiki/compn3.json',w4='textos_nuevos/wiki/compn4.json',f4='textos_nuevos/wiki/gptqf4.json').items()}
for k,j in J.items(): print(k,j.get('bytes_internos'),len(j['nll_ensayo']),'PPL ensayo %.4f'%np.exp(np.mean(j['nll_ensayo'])),j.get('s_cuantizar'))
o=np.array(J['orig']['nll_ensayo'])
for a,b in(('n2','orig'),('w3','orig'),('s3','orig'),('s4','orig'),('f4','orig'),('s3','w3'),('s4','w4'),('s3','s4'),('s3','f4')):
 d=np.array(J[a]['nll_ensayo'])-np.array(J[b]['nll_ensayo']);print(a,b,'dln %.4f ee %.4f sd %.4f'%(d.mean(),d.std(ddof=1)/len(d)**.5,d.std(ddof=1)))
ks=list(J['s3']['err']);T=[k.split('.',1)[1] for k in ks]
e=lambda q:np.array([J[q]['err'][k][1] for k in ks])
print('w3 == n3 err max rel dif',abs(e('w3')/e('n3')-1).max())
for t in sorted(set(T)):
 i=[j for j,x in enumerate(T) if x==t];print('%-18s'%t,'e3(s) %.4f'%np.median(e('s3')[i]),'n2/n3 %.2f [%.2f %.2f]'%(np.median((e('n2')/e('n3'))[i]),(e('n2')/e('n3'))[i].min(),(e('n2')/e('n3'))[i].max()),'s3/s4 %.2f [%.2f %.2f]'%(np.median((e('s3')/e('s4'))[i]),(e('s3')/e('s4'))[i].min(),(e('s3')/e('s4'))[i].max()),'s3/n3 %.3f'%np.median((e('s3')/e('w3'))[i]))
