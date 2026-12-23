"""Verificar las dos vías de la red por separado en todas las posiciones de ambos lotes."""
from ejecutar import *
out={}
for f in ['fresh','audit']:
    ids=np.load(base/(f+'.npy'))
    out[f]={}
    for path in ('lote','incremental'):
        mism=[];orig=[];total=0
        for i,seq in enumerate(ids):
            h=m.hidden(seq[None]) if path=='lote' else np.stack([red.step(token,j) for j,token in enumerate(seq[:-1])])
            z=(h@W.T).argmax(1)
            for j,v in enumerate(h):
                a=directa(v);b4=cuatro(v)
                if a!=b4:mism.append([i,j,a,b4])
                if z[j]!=b4:orig.append([i,j,int(z[j]),b4])
                total+=1
        out[f][path]=dict(total=total,vs_directa=mism,vs_lote_fp32=orig)
        print(f,path,total,len(mism),len(orig),flush=True)
        (base/'todos.json').write_text(json.dumps(out,indent=2)+'\n')
        assert not mism
