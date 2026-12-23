import json,glob,sys,numpy as np
n=int(sys.argv[1]);R={}
for f in glob.glob(f'out/ppl_dev_152_{n}_*.json'): x=json.load(open(f));R[x['brazo']]=x
assert len({x['sha'] for x in R.values()})==1
ix=np.random.default_rng(7).integers(0,n,(20000,n));A={k:np.array(x['nll']) for k,x in R.items()};sal=dict(ppl={},pares={})
for k,x in sorted(R.items()):
    d=100*(np.exp(A[k].mean()-A['original'].mean())-1);sal['ppl'][k]=dict(ppl=float(np.exp(A[k].mean())),bytes_capas=x['bytes_capas'],frente_original_pct=float(d));print(f"{k:12s} PPL {np.exp(A[k].mean()):8.3f}  +{d:7.2f} %  bytes capas {x['bytes_capas']:,}")
P=[(f'{m}_b{b}',f'codec_b{b}') for b in (2,3) for m in ('rej64','aqlm','rej256','mixto','e8p')]+[(f'{m}_b{b}',f'rej64_b{b}') for b in (2,3) for m in ('aqlm','rej256','mixto')]
for a,b in P:
    if a in A and b in A:
        d=A[a]-A[b];q=np.quantile(d[ix].mean(1),[.025,.975]);z=[float(100*(np.exp(v)-1)) for v in (d.mean(),*q)];sal['pares'][a+' / '+b]=dict(cambio_pct=z,ventanas_mejor=int((d<0).sum()),dif_bytes=R[a]['bytes_capas']-R[b]['bytes_capas']);print(f'{a} frente a {b}: {z[0]:+.2f} % [{z[1]:+.2f}, {z[2]:+.2f}]  mejora en {(d<0).sum()}/{n}  bytes {R[a]["bytes_capas"]-R[b]["bytes_capas"]:+,}')
json.dump(sal,open('out/examen.json','w'),indent=1)
