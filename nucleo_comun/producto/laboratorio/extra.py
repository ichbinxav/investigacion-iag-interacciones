import json, random, numpy as np, contextlib, io, warnings
warnings.filterwarnings('ignore')
with contextlib.redirect_stdout(io.StringIO()):
    import mezclas as m
    # reutiliza las definiciones de panel.py sin repetir su bucle
    exec(open('panel.py').read().split("R=[uno(s)")[0])
def uno2(sem):
    r=np.random.default_rng(sem).permutation(442); a,b,e=r[:142],r[142:292],r[292:]
    w=fit(np.c_[F,M][a],y[a]); S=pred(w,np.c_[F,M]); t=np.quantile(S[a],.75); ref=S>=t; P={};sd={}
    for s in SUB:
        X=np.c_[F,M[:,list(s)]]; v=fit(X[a],S[a]); P[s]=pred(v,X); sd[s]=np.sqrt(((P[s][a]-S[a])**2).sum()/max(1,142-X.shape[1]-1))
    o=[()]
    while len(o[-1])<4: o.append(min((tuple(sorted(o[-1]+(j,))) for j in range(4) if j not in o[-1]),key=lambda s:sd[s]))
    def corre(z,pas):
        n=np.full(442,4); d=ref.copy(); ro=np.full(442,len(pas)); viv=np.ones(442,bool)
        for k,s in enumerate(pas):
            p=viv&(abs(P[s]-t)>z*sd[s]); n[p]=len(s); ro[p]=k; d[p]=(P[s]>=t)[p]; viv&=~p
        return n,d,ro
    out={}
    for nom_,pas in (('nada_o_todo',[o[0]]),('TG_o_todo',[o[0],o[1]]),('secuencial',o[:-1])):
        zs=np.inf
        for z in Z:
            if cp(int((corre(z,pas)[1]!=ref)[b].sum()),150)<=.05: zs=z
            else: break
        n,d,ro=(v[e] for v in corre(zs,pas)); R=ref[e]
        out[nom_]=[n.mean(),(d!=R).mean(),(ro>0).mean(),ro.mean(),(R&~d).sum()/max(1,R.sum())]
    return out
Q=[uno2(s) for s in range(200)]
res={k:dict(zip(('determinaciones','discrepancia','con_extraccion','rondas_medias','seguimientos_perdidos'),np.mean([q[k] for q in Q],0).round(4).tolist())) for k in Q[0]}
d=np.array([q['nada_o_todo'][0] for q in Q]); s=np.array([q['secuencial'][0] for q in Q])
res['sec_gana_a_nada_o_todo']=[int((s<d).sum()),int((s==d).sum()),int((s>d).sum())]
# Mezclas con ensayo que no ve un positivo con prob. 1-Se (independiente; sin falsos positivos ni dilución)
def err(p,g,Se,n,modo,rng):
    z=[rng.random()<p for _ in range(n)]; T=perd=falsos=0
    def test(v):
        nonlocal T; T+=1; return any(v) and rng.random()<Se
    if modo=='tres_fases':
        _,a,b=m.tres(p,g)
        for i in range(0,n,a):
            v=z[i:i+a]
            if not test(v): perd+=sum(v); continue
            for j in range(0,len(v),b):
                u=v[j:j+b]
                if not test(u): perd+=sum(u); continue
                r=[test([x]) for x in u]; perd+=sum(1 for x,o in zip(u,r) if x and not o)
        return T/n,perd/sum(z),0.
    s,X=(m.encajado(p,g)[1:] if modo!='dorfman' else (m.dorf(p,g)[1],None)); i=0
    while i<n:
        k=min(s,n-i); v=z[i:i+k]
        if not test(v): perd+=sum(v); i+=k; continue
        if modo=='dorfman':
            r=[test([x]) for x in v]; perd+=sum(1 for x,o in zip(v,r) if x and not o); i+=k; continue
        while k>1:
            x=X[k]
            if test(z[i:i+x]): k=x
            else: perd+=sum(z[i:i+x]); i+=x; k-=x
        if modo=='encajado+confirmar' and not test([z[i]]): perd+=z[i]
        elif not z[i]: falsos+=1
        i+=1
    return T/n,perd/sum(z),falsos/n
rng=random.Random(3); res['con_fallos']=[]
for p in (.01,.05):
    for modo in ('dorfman','tres_fases','encajado','encajado+confirmar'):
        res['con_fallos'].append([p,modo,'Se=0.98',*[round(v,4) for v in err(p,16,.98,150000,modo,rng)]])
from math import log,ceil
res['casos_sin_fallo_para_certificar_95']={r:ceil(log(.05)/log(1-r)) for r in (.05,.01,.001)}
print(json.dumps(res,indent=1)); json.dump(res,open('extra.json','w'),indent=1)
