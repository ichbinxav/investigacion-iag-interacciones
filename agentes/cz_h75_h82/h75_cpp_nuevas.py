"""Modo 8 frente a todos los modos, semillas nuevas. Uso: prog CARPETA_h82 BINARIO"""
import sys,subprocess,csv,collections,statistics as s,random
sys.path.insert(0,sys.argv[1])
from quotient import world
b=collections.defaultdict(list)
for kind,k in [('random',16),('grid',25)]:
    for dup in (64,256):
        rows=[]
        for seed in range(3500000,3500015):
            a,o,qs=world(seed,kind,k,dup);rows.append(f'{int(kind=="grid")} {dup} {seed} {len(o)}')
            rows+=[' '.join(map(str,[*(t[j] for t in a),x])) for j,x in enumerate(o)]+[f'{x} {g}' for x,g in qs]
        for r in csv.DictReader(subprocess.check_output([sys.argv[2]],input='\n'.join(rows)+'\n',text=True).splitlines()):
            b[kind,dup,int(r['mode']),int(r['seed'])].append((float(r['total']),float(r['tail'])))
        f=lambda m,j:s.mean(s.median(x[j] for x in v) for q,v in b.items() if q[:3]==(kind,dup,m))
        print(kind,dup,*[f'{m}:{f(m,0):.1f}/{f(m,1):.2f}' for m in range(9)],
          'consultas para que 8 amortice frente a 2:',round((f(8,0)-f(2,0))/((f(2,1)-f(8,1))/11)+50),flush=True)
