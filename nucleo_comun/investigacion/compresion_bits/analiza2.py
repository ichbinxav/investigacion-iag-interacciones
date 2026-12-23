"""Segunda parte: primera/ultima (trapecio), curvas por bit, mochila, division en mitades y comprobaciones exactas."""
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('analiza.py').read())
OUT=open('resultados2.txt','w')
F=lambda q:cal(q)
p_('== A. ensayo de 12 conjuntos (24 ventanas, tope 4, sueltas y conjunto con identicas reglas)')
b24=np.array(json.load(open(B+'/intercambios_05B/base_paso_bloque_b3_m15.json'))['nll_base'])
s24v={(r['grupo'],-1):np.array(r['nll'])-b24 for r in prev if r['tipo']=='bajada'}
for l in open(B+'/intercambios_05B/sondas_paso_bloque_b3_m15.jsonl'):
    r=json.loads(l); s24v[r['grupo'],1]=np.array(r['nll'])-b24
for r in prev:
    if r['tipo']=='conjunto':
        A=sum(s24v[k] for k in r['cambios'].items()); D=np.array(r['nll'])-b24; e=D-A; p_(r['orden'],len(r['cambios']),'suma',float(A.mean()),'real',float(D.mean()),'resto',float(e.mean()),'ee',ee(e))
p_('sueltas del sencillo en 64 ventanas que NO son el mismo cambio (tope 6 frente a 4), bytes:',[(k,nb(mv(PART,{k:d},4))-nb(PART),nb(mv(PART,{k:d}))-nb(PART)) for k,d in CAMB.items() if id_(mv(PART,{k:d},4))!=id_(mv(PART,{k:d}))])
exact=[(k,d) for k,d in CAMB.items() if id_(mv(PART,{k:d},4))==id_(mv(PART,{k:d}))]
p_('\n== B. trapecio: media de primera y ultima. Exacto si solo hay interacciones de a pares')
cur='sencillo'; pasos=[('partida','sencillo',CAMB,4)]
for h in H:
    if h['aceptada']:
        c=[c for c in h['candidatos'] if c['regla']==h['elegido']][0]; pasos.append((cur,f"r{h['ronda']}",c['cambios'],6)); cur=f"r{h['ronda']}"
for a,b,ch,t in pasos:
    pa,pb=bd[a],bd[b]; assert id_(mv(pa,ch,t))==id_(pb); D=F(pb)-F(pa); P=[];U=[];K=[]
    for k,d in ch.items():
        q1=mv(pa,{k:d},t); q2=mv(pa,{x:y for x,y in ch.items() if x!=k},t)
        if tiene(q1) and tiene(q2): P.append(F(q1)-F(pa)); U.append(F(pb)-F(q2)); K.append(k)
    if len(K)<2: p_(a,b,'solo',len(K),'de',len(ch)); continue
    P,U=np.array(P),np.array(U); s=lambda M:float(M.mean(1).sum()); r=D-(P+U).sum(0)/2
    p_(a,'->',b,'grupos con ambas',len(K),'de',len(ch),'| suma primera',s(P),'| suma ultima',s(U),'| trapecio',(s(P)+s(U))/2,'| real',float(D.mean()),'| (parcial: no comparable con real si faltan grupos) cociente ultima/primera',s(U)/s(P))
    o=np.argsort(-(U-P).mean(1)); p_('   mayores ultima-primera:',[(K[i],round(float(P[i].mean()),4),round(float(U[i].mean()),4)) for i in o[:7]],'menores:',[(K[i],round(float((U-P)[i].mean()),4)) for i in o[-3:]])
p_('\n== C. curva por bit desde la partida')
sp={k:(float(v[0].mean()),v[1]) for k,v in S['partida'].items()}
for f in ('attn','mlp'):
    for x,y in ((2,1),(3,2),(-2,-1)):
        q=[sp[k,x][0]/sp[k,y][0] for k in G if k.endswith(f) and (k,x) in sp and (k,y) in sp and abs(sp[k,y][0])>.002 and sp[k,x][1]!=sp[k,y][1]]
        if q: p_(f,f'd({x})/d({y}) mediana',float(np.median(q)),'cuartiles',np.round(np.quantile(q,[.25,.75]),2),'n',len(q))
nc=[];nm=0
for k in G:
    pts=sorted(dict([(0,0.)]+[(sp[k,d][1],sp[k,d][0]) for d in (-2,-1,1,2,3) if (k,d) in sp]).items()); sl=[(y2-y1)/(x2-x1) for (x1,y1),(x2,y2) in zip(pts,pts[1:])]
    if any(b<a-1e-12 for a,b in zip(sl,sl[1:])): nc.append(k)
p_('grupos con curva no convexa',len(nc),'de',len(G)); p_('subidas de bit que empeoran',sum(1 for (k,d),v in sp.items() if d>0 and v[0]>0),'de',sum(1 for (k,d) in sp if d>0),'| bajadas que mejoran',sum(1 for (k,d),v in sp.items() if d<0 and v[0]<0),'de',sum(1 for (k,d) in sp if d<0))
def dp(op,tope,U=2048):
    ks=sorted(op); O={k:[(0,0.,0)]+op[k] for k in ks}; mn={k:min(b for *_,b in O[k])//U for k in ks}; cap=tope//U-sum(mn.values()); cap=min(cap,sum(max(b for *_,b in O[k])//U-mn[k] for k in ks)); f=np.zeros(cap+1); el=[]
    for k in ks:
        g=np.full(cap+1,np.inf); c=np.zeros(cap+1,int)
        for i,(a,d,b) in enumerate(O[k]):
            q=b//U-mn[k]
            if q>cap: continue
            h=np.full(cap+1,np.inf); h[q:]=f[:cap+1-q]+d; r=h<g-1e-15; g[r]=h[r]; c[r]=i
        f=g; el.append(c)
    r=int(np.argmin(f)); v=float(f[r]); ch={}
    for k,c in zip(ks[::-1],el[::-1]):
        i=c[r]; a,d,b=O[k][i]; r-=b//U-mn[k]
        if a: ch[k]=a
    return ch,v
def lagr(op,tope):
    """cota dual: max_l sum_k min_j(d+l b) - l*tope; y mejor reparto factible visto en la busqueda"""
    best=-1e9; fac=(0.,None); O={k:[(0,0.,0)]+op[k] for k in op}
    for l in np.r_[0,np.geomspace(1e-11,1e-5,3000)]:
        e=[min(O[k],key=lambda t:t[1]+l*t[2]) for k in O]; best=max(best,sum(t[1]+l*t[2] for t in e)-l*tope)
        if sum(t[2] for t in e)<=tope: fac=min(fac,(sum(t[1] for t in e),1),key=lambda t:t[0])
    return best,fac[0]
CAP=185236167-nb(PART)
def ops(ix,dd): return {k:[(d,float(S['partida'][k,d][0][ix].mean()),S['partida'][k,d][1]) for d in dd if (k,d) in S['partida']] for k in G}
p_('\n== D. mochila sobre sueltas medidas desde la partida')
for nom,dd in (('+-1',(-1,1)),('todos',(-2,-1,1,2,3))):
    o=ops(np.arange(64),dd); ch,v=dp(o,CAP); lb,vo=lagr(o,CAP); p_(nom,'optimo exacto de la suma',v,'cota dual',round(lb,6),'mejor por multiplicador',round(vo,6),'hueco dual',round(v-lb,6),'coincide con el guardado',ch==C['una_ronda_nueva' if nom=='+-1' else 'una_pasada_medida']['cambios'])
    if nom=='todos': chT=ch
rng=np.random.default_rng(3); a=[]
for _ in range(20):
    q=rng.permutation(64); h1,h2=q[:32],q[32:]; ch,v=dp(ops(h1,(-2,-1,1,2,3)),CAP); a.append((v,sum(float(S['partida'][k][0][h2].mean()) for k in ch.items()),dp(ops(h2,(-2,-1,1,2,3)),CAP)[1]))
a=np.array(a); p_('mitades (20): suma con las que eligen',float(a[:,0].mean()),'en las otras 32',float(a[:,1].mean()),'| optimo de las otras 32',float(a[:,2].mean()))
p_('\n== E. comprobaciones exactas con casos pequenos')
rng=np.random.default_rng(0); m1=0;m2=0;viol=0
for _ in range(300):
    K=6; f=-rng.random(K); I=np.triu(rng.normal(size=(K,K))*.2,1); V=lambda x:f@x+x@I@x; one=np.ones(K); e=np.eye(K); tr=.5*sum(V(e[i])+V(one)-V(one-e[i]) for i in range(K)); m1=max(m1,abs(tr-V(one)))
    c=rng.integers(1,5,K); X=[np.array(x) for x in itertools.product((0,1),repeat=K) if np.dot(x,c)<=8]; A=[f@x for x in X]; T=np.array([V(x) for x in X]); i=int(np.argmin(A)); res=T-np.array(A); viol+= T[i]-T.min()>res[i]-res.min()+1e-12
    I3=rng.normal()*.1; m2=max(m2,abs(.5*sum((V(e[i]))+(V(one)+I3)-V(one-e[i]) for i in range(K))-(V(one)+I3)-I3*(K/2-1)))
p_('trapecio con pares, error max',m1,'| con un termino de orden K, error frente a (K/2-1)*I max',m2,'| violaciones de la cota arrepentimiento<=R(xg)-min R',viol,'de 300')
for m in (1,2,3):
    K=2*m; eta=.01; S1=set(range(m)); V=lambda x:-len(x)+sum((eta if set(q)<=S1 else -eta if not set(q)&S1 else 0) for q in itertools.combinations(x,2)); T={x:V(x) for x in itertools.combinations(range(K),m)}; p_('adversario m',m,'arrepentimiento',round(T[tuple(range(m))]-min(T.values()),6),'formula eta*m(m-1)',eta*m*(m-1))
p_('\n== F. cota de arrepentimiento tras medir UNA vez el conjunto, si ningun reparto rinde mas de rho por encima de su suma')
for nom,bn,M,D in conj:
    if bn=='partida' and not nom.startswith('sencillo'): p_(nom,'R(xg)=',float((D-M.sum(0)).mean()),'real',float(D.mean()))
p_('mejora real de r5 desde la partida',float((cal(bd['r5'])-cal(PART)).mean()))
p_('\n== G. encogimiento constante: aprendido en los 3 controles y juzgado en r1 (otra base)')
q=[(float(M.sum(0).mean()),float(D.mean())) for n,b,M,D in conj if b=='partida' and not n.startswith('sencillo')]; c=sum(a*b for a,b in q)/sum(a*a for a,_ in q); p_('factor',c)
for n,b,M,D in conj:
    if n.startswith('r1'): s_=float(M.sum(0).mean()); p_(n,'suma',s_,'encogida',c*s_,'real',float(D.mean()))
