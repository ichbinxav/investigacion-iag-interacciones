"""Q22 sin ruido: cota inferior demostrada y reparto de preguntas que se acerca a ella.
COTA. Metodo que nunca falla en una ley guardada c (prob. p_c) y que, para una ley a sacada al azar de las 2^64, se equivoca con prob <= delta.
 Fijado el azar interno es un arbol. Con la ley c se acaba en una hoja que responde c, tras m_c respuestas independientes; leyes distintas,
 hojas distintas. A esa hoja llegan 2^-m_c de todas las leyes, y todas menos c reciben respuesta falsa:
 suma 2^-m_c <= delta + K/2^64. Por Gibbs, suma p_c m_c >= H(p) - log2(delta+K/2^64). Para arboles al azar, igual (Jensen). +1 por b.
 Ley nueva: una hoja a profundidad m<64 que no sea de una guardada falla en la mitad o mas de sus leyes; por eso la media es >= 64(1-3 delta).
 El reparto m_c = techo(log2(1/(delta w_c))) la alcanza salvo: redondeo (<1), exigir unicidad y no conocer p.
MEJORA. ajusta(): el redondeo deja presupuesto sin gastar; se devuelve a las leyes mas vistas. La garantia es la misma: suma 2^-m_c <= delta."""
import sys, math, random, pathlib, json
R=pathlib.Path(__file__).resolve().parents[2]
g={}; src=(R/'phi/iag_q/a2_q21_q22.py').read_text().split('def guarda(')[0]
g['__file__']=str(R/'phi/iag_q/a2_q21_q22.py'); exec(src,g); par,Sistema,n=g['par'],g['Sistema'],64
def ajusta(mem,tot,delta,d):
    W={c:k-d for c,k in mem.items()}; T=sum(W.values()); L=[[max(1,math.ceil(math.log2(T/(delta*w)))),c] for c,w in W.items()]
    libre=delta-math.fsum(2.**-m for m,_ in L); L.sort(key=lambda t:-mem[t[1]])
    for t in L:                       # bajar m en 1 cuesta 2^-m mas de presupuesto
        while t[0]>1 and 2.**-t[0]<=libre*(1-1e-12): libre-=2.**-t[0]; t[0]-=1
    return sorted(((m,c) for m,c in L),key=lambda t:t[0])
def nuevo(tasks,delta,d=.8,s=123):
    rng=random.Random(s); mem={}; cost=err=peor=tot=0; maxs=0.
    for a,b in tasks:
        c0=cost; cost+=1; S=Sistema(); m=0; pred=None; viv=ajusta(mem,tot,delta,d) if mem else []
        maxs=max(maxs,math.fsum(2.**-t[0] for t in viv)/delta)
        while viv:
            if len(viv)==1 and viv[0][0]<=m: pred=viv[0][1]; break
            if viv[0][0]>=n: break
            x=rng.getrandbits(n)
            if not S.reduce(x)[0]: continue
            y=par(a&x); cost+=1; m+=1; S.mete(x,y); viv=[t for t in viv if par(t[1]&x)==y]
        if pred is None:
            for j in S.libres(): S.mete(1<<j,a>>j&1); cost+=1
            pred=S.sol()
        mem[pred]=mem.get(pred,0)+1; tot+=1; err+=pred!=a; peor=max(peor,cost-c0)
    assert maxs<=1+1e-9
    return dict(preguntas=cost,errores=err,peor_tarea=peor)
if __name__=='__main__':
    out=[]
    for s in map(int,sys.argv[2:]):
        dl=float(sys.argv[1]); T=g['tareas'](s); vis={}; nuevas=0; bib=set(); suelo=0.; cuenta={}
        for a,_ in T: cuenta[a]=cuenta.get(a,0)+1
        for a,_ in T:                       # suelo en media, regalando que se sepa si la tarea es nueva o repetida y las 32 leyes iguales de probables
            if a not in vis: nuevas+=1; suelo+=1+64*(1-3*dl)     # nueva: casi todo el arbol tiene que llegar a 64
            else: suelo+=1+math.log2(len(bib))+math.log2(1/dl)
            vis[a]=1
            if cuenta[a]>1: bib.add(a)
        r=dict(semilla=s,delta=dl,leyes_nuevas=nuevas,original=g['q22'](T,dl),antes=g['mejor'](T,dl),ahora=nuevo(T,dl),suelo=round(suelo)); out.append(r)
        print(s,dl,nuevas,*[(k,r[k]['preguntas'],r[k]['errores']) for k in('original','antes','ahora')],'suelo',round(suelo),flush=True)
    f=pathlib.Path(__file__).with_name('cota_memoria.json'); A=json.loads(f.read_text()) if f.exists() else []
    f.write_text(json.dumps([x for x in A if (x['semilla'],x['delta']) not in {(y['semilla'],y['delta']) for y in out}]+out,indent=0))
