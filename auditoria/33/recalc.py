# Recalcula el examen, prueba bloques de ventanas y Holm, y busca solapes. Uso: recalc.py RAIZ
import json,glob,sys,numpy as np
R=sys.argv[1]+'/vectores_05B/';D={}
for f in glob.glob(R+'out/ppl_dev_152_512_*.json'):
    x=json.load(open(f));D[x['brazo']]=(np.array(x['nll']),x['sha'],x['bytes_capas'])
print('sha unicos',len({v[1] for v in D.values()}),'largos',{len(v[0]) for v in D.values()})
def bloque(d,L,B=20000,s=11):
    g=np.random.default_rng(s);n=len(d);k=n//L;c=np.concatenate([d,d[:L]]);cs=np.r_[0,np.cumsum(c)];out=[]
    st=g.integers(0,n,(B,k));return ((cs[st+L]-cs[st]).sum(1)/(k*L))
for a,b in [(m+f'_b{b}',r+f'_b{b}') for b in (2,3) for m,r in (('rej64','codec'),('aqlm','codec'),('rej256','codec'),('mixto','codec'),('rej256','rej64'),('mixto','rej256')) if m+f'_b{b}' in D]:
    d=D[a][0]-D[b][0];t=[]
    for L in (1,8,32,64):
        q=np.quantile(bloque(d,L),[.025,.975]);t.append('L%d [%.1f %.1f]'%(L,*(100*(np.exp(q)-1))))
    e=d-d.mean();ac=[round(float((e[:-k]*e[k:]).mean()/e.var()),2) for k in (1,2,4,8,16)]
    m=np.median(d);tr=np.sort(d)[26:-26].mean()
    print(f'{a}/{b}: {100*(np.exp(d.mean())-1):+.2f}%',*t,'autocorr',ac,'mediana %+.1f%% recortada %+.1f%%'%(100*(np.exp(m)-1),100*(np.exp(tr)-1)),'z',round(d.mean()/(d.std(ddof=1)/len(d)**.5),1),'mejor',int((d<0).sum()))
o=D['original'][0];d=D['rej64_b2'][0]-D['codec_b2'][0];print('ventana peor',int(d.argmax()),d.max(),'corr nll original-dif',np.corrcoef(o,d)[0,1])
v=np.load(R+'datos/vent_dev_152_512.npy');print('ventanas dev',v.shape,'filas repetidas',len(v)-len(np.unique(v,axis=0)))
c=np.load(R+'datos/vent_cal_4000_64.npy');g=lambda a,k=13:{tuple(r[i:i+k]) for r in a for i in range(len(r)-k+1)};print('13-gramas comunes dev/cal(64 vent)',len(g(v)&g(c)))
