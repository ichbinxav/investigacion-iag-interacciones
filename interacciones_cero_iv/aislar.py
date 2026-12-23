"""Reevaluar solo las posiciones discordantes por las dos vías, con ambos estados."""
from ejecutar import *
report=[]
for name in ['fresh','audit']:
    ids=np.load(base/(name+'.npy'))
    for i,seq in enumerate(ids):
        a=m.hidden(seq[None])
        v=np.stack([red.step(token,j) for j,token in enumerate(seq[:-1])])
        p=(a@W.T).argmax(1);r=(v@W.T).argmax(1)
        for t in np.flatnonzero(p!=r):
            row=dict(datos=name,ventana=i,posicion=int(t))
            for k,x in [('lote',a[t]),('incremental',v[t])]:
                d=directa(x);c=cuatro(x)
                assert c==d
                row[k]=[int(p[t] if k=='lote' else r[t]),d,c]
            report.append(row)
print(report)
(base/'aislar.json').write_text(json.dumps(report,indent=2)+'\n')
