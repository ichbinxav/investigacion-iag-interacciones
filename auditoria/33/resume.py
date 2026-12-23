# Resume mide.jsonl: por matriz y bits, media de las semillas, dispersion y razones emparejadas. resume.py mide.jsonl
import json,sys,collections,numpy as np
D=collections.defaultdict(dict)
for l in open(sys.argv[1]):r=json.loads(l);D[r['b'],r['m'],r['q']][r['s']]=r['pond']
for b in (2,3):
    ms=sorted({k[1] for k in D if k[0]==b});print('\nbits',b,'matrices',ms)
    for q in ('codec','rej64','rej256','codec+escala','rej64+escala'):print('  dispersion entre semillas (CV %)',q.ljust(14),[round(100*np.std(list(D[b,m,q].values()),ddof=1)/np.mean(list(D[b,m,q].values())),1) for m in ms],'n',[len(D[b,m,q]) for m in ms])
    for a,c in (('rej64','codec'),('rej256','codec'),('rej256','rej64'),('rej64_fp16','rej64'),('rej256_fp16','rej256'),('rej64_nueva','rej64'),('rej256_nueva','rej256'),('codec+escala','codec'),('rej64','codec+escala'),('rej256','codec+escala'),('rej64+escala','codec+escala'),('rej256+escala','rej64+escala'),('rej256_nueva+escala','rej256+escala'),('rej64_nueva+escala','rej64+escala'),('rej64+escala','codec'),('rej64+escala','rej64')):
        z=[];o=[]
        for m in ms:
            s=sorted(set(D[b,m,a])&set(D[b,m,c]));u=np.array([np.log(D[b,m,a][i]/D[b,m,c][i]) for i in s]);z.append(u);o.append(f'{100*(np.exp(u.mean())-1):+.1f}')
        n=min(map(len,z));Z=np.array([u[:n] for u in z]).mean(0);print(f'  {a:20s}/ {c:14s}{100*(np.exp(np.mean([u.mean() for u in z]))-1):+6.2f} %',o,'por semilla: de %+.1f a %+.1f'%(100*(np.exp(Z.min())-1),100*(np.exp(Z.max())-1)),'EE %.2f'%(100*Z.std(ddof=1)/n**.5) if n>1 else '')
