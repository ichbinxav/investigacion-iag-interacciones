"""Se parece el filtro de documentos 'prior' a las etiquetas mas de lo creible? Banco entero."""
import sys;from pathlib import Path;from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'politicas_contexto'));import common as c
for d in('wiki','hot'):
    C=Counter();dup=0;n=0
    for s in c.load():
        if s['domain']!=d: continue
        if len(set(s['titles']))<len(s['titles']): dup+=1;continue
        n+=1;g={s['titles'].index(t) for t in s['support']['title'] if t in s['titles']};p={j for j,_ in s['plans']['prior']}
        C[len(g),len(p-g),len(g-p)]+=1
    print(d,'titulos repetidos (manda todo)',dup,'| (docs con etiqueta, sobran, faltan):',C.most_common(12),'| exactos',sum(v for k,v in C.items() if k[1]==k[2]==0),'de',n)
