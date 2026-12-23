"vidas en marcha, lado a lado. Uso: mira.py carpeta [desde]"
import json,glob,sys
D=sys.argv[1]; d0=int(sys.argv[2]) if len(sys.argv)>2 else 0; R={}
for f in sorted(glob.glob(D+'/vida_*.jsonl')):
    n=f.split('/')[-1][5:-6]
    for l in open(f): r=json.loads(l); R.setdefault(r['k'],{})[n]=r
ns=sorted({n for x in R.values() for n in x}); print(' '*20,*[f'{n:>24s}' for n in ns])
for k in sorted(R):
    if k<d0: continue
    x=R[k]; q=next(iter(x.values())); print(f"{k:3d} {q['tipo']:9s} {q['eps']:5}", *[f"{x[n]['coste']:6.0f} p{x[n]['piezas']:<2d}{','.join(f for f in x[n]['fam'] if f!='cat')[:15]:15s}" if n in x else ' '*24 for n in ns])
