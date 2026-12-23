"""Aditividad del reparto de bits con las medidas guardadas (solo lectura). Sin GPU, sin modelo."""
import json, hashlib, math, itertools, os
import numpy as np
B=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')); W=B+'/rondas_05B/'; OUT=open('resultados.txt','w')
def p_(*x):
    s=' '.join(str(round(v,4)) if isinstance(v,float) else str(v) for v in x); print(s,flush=True); OUT.write(s+'\n'); OUT.flush()
j=json.load(open(W+'mps/plan.json')); G={k:v for k,v in j['grupos'].items() if k!='embed'}
PART={n:np.array([b for i,R,b in v],np.int8) for n,v in j['plan'].items()}
z=np.load(W+'mps/escalas.npz'); cols={n:len(z[n]) for n in PART}
R={n:np.array([r for i,r,b in v]) for n,v in j['plan'].items()}
cab={n:sum(13+len(f'weight:{n}:{i}'.encode()) for i,r,b in v) for n,v in j['plan'].items()}
def nb(p): return j['fuera_del_plan']+sum(int((R[n]*(cols[n]//128)*(16*p[n].astype(int)+2)).sum())+cab[n] for n in p)
def mv(p,ch,tope=6):
    q=dict(p)
    for k,d in ch.items():
        for n in G[k]: q[n]=np.clip(p[n].astype(int)+d,2,tope).astype(np.int8)
    return q
def id_(p): return hashlib.sha256(b''.join(n.encode()+p[n].tobytes() for n in sorted(p))).hexdigest()[:16]
assert nb(PART)==j['bytes_base']
DB={}
for l in open(W+'mediciones.jsonl'):
    x=json.loads(l); DB[x['particion'],x['id']]=(np.array(x['nll']),x['etiqueta'],x['bytes'])
cal=lambda p: DB['calibracion',id_(p)][0]
tiene=lambda p,part='calibracion':(part,id_(p)) in DB
prev=[json.loads(l) for l in open(B+'/intercambios_05B/resultados.jsonl')]; CAMB=prev[-1]['sencillo']
SENC=mv(PART,CAMB,4); H=json.load(open(W+'historia.json')); C=json.load(open(W+'controles.json'))['planes']
bases=[('partida',PART),('sencillo',SENC)]; p=SENC
for h in H:
    if h['aceptada']:
        p=mv(p,[c for c in h['candidatos'] if c['regla']==h['elegido']][0]['cambios']); bases.append((f"r{h['ronda']}",p))
for n,b in bases: p_('base',n,nb(b),tiene(b))
def singles(b):
    n0=cal(b); s={}
    for k in G:
        for d in (-2,-1,1,2,3):
            q=mv(b,{k:d})
            if id_(q)!=id_(b) and tiene(q): s[k,d]=(cal(q)-n0,nb(q)-nb(b))
    return s
S={n:singles(b) for n,b in bases}
p_('sueltas por base',{n:len(s) for n,s in S.items()})
def ee(v): return float(v.std(ddof=1)/len(v)**.5)
# --- conjuntos
conj=[]
def add(nom,bn,b,ch,q=None):
    q=q or mv(b,ch); n0=cal(b); s=S[bn]; falta=[k for k in ch.items() if k not in s and id_(mv(b,dict([k])))!=id_(b)]
    if falta or not tiene(q): p_('omitido',nom,'faltan',falta,'medido',tiene(q)); return
    M=np.array([s[k][0] for k in ch.items() if k in s]); conj.append((nom,bn,M,cal(q)-n0))
# el sencillo usa tope 4: se comprueba que coincide con una suelta medida
ch=dict(CAMB); ok=all(id_(mv(PART,{k:d},4))==id_(mv(PART,{k:d})) for k,d in ch.items()); p_('sencillo: tope 4 igual a tope 6 en todos los grupos',ok,[k for k,d in ch.items() if id_(mv(PART,{k:d},4))!=id_(mv(PART,{k:d}))])
add('sencillo (elegido con otras 24 ventanas)','partida',PART,ch,SENC)
for n,c in C.items(): add(n,'partida',PART,c['cambios'])
bd=dict(bases); cur='sencillo'
for h in H:
    for c in h['candidatos']:
        if c['cambios']: add(f"r{h['ronda']} {c['regla']}",cur,bd[cur],c['cambios'])
    if h['aceptada']: cur=f"r{h['ronda']}"
def theta(M,D):
    """raiz de prod(1+t d)=1+t D"""
    d=M.mean(1); D=float(D.mean()); f=lambda t: (np.prod(1+t*d)-1)/t-D
    lo,hi=1e-6,min(1/abs(d.min()),1/abs(D))*.999
    if f(lo)*f(hi)>0: return float('nan')
    for _ in range(80):
        m=(lo+hi)/2; lo,hi=(m,hi) if f(m)*f(lo)>0 else (lo,m)
    return (lo+hi)/2
p_('\n== 1. suma frente a conjunto, MISMAS 64 ventanas'); p_('nombre | base | n | suma | real | resto | ee(resto) | real/suma | theta | corr por ventana')
for nom,bn,M,D in conj:
    r=D-M.sum(0); p_(nom,'|',bn,'|',len(M),'|',float(M.sum(0).mean()),'|',float(D.mean()),'|',float(r.mean()),'|',ee(r),'|',float(D.mean()/M.sum(0).mean()),'|',theta(M,D),'|',float(np.corrcoef(D,M.sum(0))[0,1]))
p_('\n== 2. sueltas al cambiar de base: pendiente d_nueva=rho*d_vieja en grupos NO tocados')
for a,b in itertools.combinations(S,2):
    pa,pb=bd[a],bd[b]; toc={k for k in G if any((pa[n]!=pb[n]).any() for n in G[k])}
    ks=[k for k in S[a] if k in S[b] and k[0] not in toc and abs(k[1])==1]
    if len(ks)<8: continue
    X=np.array([S[a][k][0] for k in ks]); Y=np.array([S[b][k][0] for k in ks]); D=float((cal(pb)-cal(pa)).mean()); f=lambda i:float((X[:,i].mean(1)*Y[:,i].mean(1)).sum()/(X[:,i].mean(1)**2).sum())
    h1,h2=np.arange(0,64,2),np.arange(1,64,2); xm=X.mean(1)
    iv=lambda i,l:float((X[:,l].mean(1)*Y[:,i].mean(1)).sum()/(X[:,l].mean(1)*X[:,i].mean(1)).sum())  # instrumento con la otra mitad
    rng=np.random.default_rng(1); bs=[f(rng.integers(0,64,64)) for _ in range(1000)]
    p_(a,'->',b,'| no tocados',len(ks),'| D',D,'| rho',f(np.arange(64)),np.round(np.quantile(bs,[.025,.975]),3),'| rho instrumentado',(iv(h1,h2)+iv(h2,h1))/2,'| theta=(rho-1)/D',(f(np.arange(64))-1)/D)
p_('\n== 3. maldicion del ganador en las sueltas y calibracion->validacion')
s24={(r['grupo'],-1):r['d'] for r in prev if r['tipo']=='bajada'}
for l in open(B+'/intercambios_05B/sondas_paso_bloque_b3_m15.jsonl'):
    r=json.loads(l); s24[r['grupo'],1]=r['d_lnppl']
ks=[k for k in CAMB.items()]; p_('sencillo: suma en las 24 ventanas que lo eligieron',sum(s24[k] for k in ks),'| suma en 64 ajenas',sum(float(S['partida'][k][0].mean()) for k in ks if k in S['partida']),'| real en 64 ajenas',float((cal(SENC)-cal(PART)).mean()))
val=lambda q:DB['validacion',id_(q)][0]
for n,q in [('sencillo',SENC)]+[(n,mv(PART,c['cambios'])) for n,c in C.items()]:
    if tiene(q,'validacion'): v=val(q)-val(PART); p_(n,'cal',float((cal(q)-cal(PART)).mean()),'val',float(v.mean()),'ee val',ee(v))
OUT.write('');
np.savez('sueltas.npz',**{f'{n}|{k}|{d}':np.r_[v[1],v[0]] for n,s in S.items() for (k,d),v in s.items()})
