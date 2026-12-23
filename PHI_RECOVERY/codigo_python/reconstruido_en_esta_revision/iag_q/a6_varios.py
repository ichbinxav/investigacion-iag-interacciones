"""Q15, Q18, Q19, Q23-25, Q26, Q27, Q29: la prueba o el rival que falta en cada uno."""
import numpy as np, json, pathlib, math, random, types, itertools as it
from itertools import combinations, product
from math import comb
np.seterr(all='ignore')
AQUI=pathlib.Path(__file__).resolve().parent
O=pathlib.Path('/private/tmp/claude-501/s/366774785156/scratchpad/phi_zip/PHI_RESEARCH/originals'); S={}
def pon(k,v): S[k]=v; print(k,json.dumps(v,default=float),flush=True)
# ------------------------------------------------ Q15: ley casi de grado 1 (un solo termino de grado mayor)
n=8; X=((np.arange(256)[:,None]>>np.arange(n))&1).astype(np.uint8); terms=[s for d in range(4) for s in combinations(range(n),d)]
F=np.stack([X[:,s].prod(axis=1) if s else np.ones(256,dtype=np.uint8) for s in terms],axis=1).astype(np.uint8)
def fit(A,b):
    a=np.column_stack((A,b)).copy(); r=0; piv=[]
    for j in range(A.shape[1]):
        p=np.flatnonzero(a[r:,j])
        if not len(p): continue
        p=p[0]+r; a[[r,p]]=a[[p,r]]; m=a[:,j].astype(bool); m[r]=False; a[m]^=a[r]; piv.append(j); r+=1
    if np.any(a[r:,-1]): return None,r
    c=np.zeros(A.shape[1],dtype=np.uint8); c[piv]=a[:r,-1]; return c,r
def q15(y,order,aud=8):
    used=0
    for d in range(1,4):
        p=sum(len(s)<=d for s in terms)
        while used<256:
            used=min(256,max(used+1,p+8)); co,rank=fit(F[order[:used],:p],y[order[:used]])
            if co is None: break
            if rank==p:
                a=order[used:used+aud]; used+=len(a)
                if np.any((F[a,:p]@co)%2!=y[a]): break
                return d,used,int(np.sum((F[:,:p]@co)%2!=y))
    return None,used,0
rng=np.random.default_rng(15); N=400; f=[i for i,s in enumerate(terms)]
def ley(tipo):
    c=np.zeros(len(terms),dtype=np.uint8); c[:9]=rng.integers(0,2,9)
    if tipo=='un termino cubico': c[rng.choice([i for i in f if len(terms[i])==3])]=1
    if tipo=='un termino cuadratico': c[rng.choice([i for i in f if len(terms[i])==2])]=1
    y=(F@c)%2
    if tipo=='un punto cambiado': y[rng.integers(256)]^=1
    if tipo=='al azar de grado 3': y=(F@rng.integers(0,2,len(terms),dtype=np.uint8))%2
    return y
r={}
for tipo in ('al azar de grado 3','un termino cuadratico','un termino cubico','un punto cambiado'):
    R=[q15(ley(tipo),rng.permutation(256)) for _ in range(N)]
    R2=[]
    for _ in range(N):
        y=ley(tipo); R2.append(q15(y,rng.permutation(256),24))
    r[tipo]=dict(aceptadas_falsas=np.mean([x[0] is not None and x[2]>0 for x in R]),preguntas=np.mean([x[1] for x in R]),aceptadas_falsas_con_24=np.mean([x[0] is not None and x[2]>0 for x in R2]),preguntas_con_24=np.mean([x[1] for x in R2]))
pon('q15_leyes_dificiles',r)
# ------------------------------------------------ Q18: arbol optimo dentro de cada clase
g=types.ModuleType('q13x'); g.__file__=str(AQUI/'a3_q13_q14.py'); exec((AQUI/'a3_q13_q14.py').read_text().split("if __name__")[0],g.__dict__)
XX=list(it.product(range(2),repeat=3)); trans=[[XX.index(tuple(x[p[i]]^b[i] for i in range(3))) for x in XX] for p in it.permutations(range(3)) for b in XX]
orb=lambda f:{sum((((f>>j)&1)^c)<<i for i,j in enumerate(t)) for t in trans for c in range(2)}
cl={min(orb(f)):sorted(orb(f)) for f in range(256)}
tot=sum(len(o)*g.optimo(np.array(o),8)[0] for o in cl.values()); 
pon('q18',dict(clases=len(cl),media_optima_sabiendo_la_clase=tot/256,media_programa=4.859375,media_real_programa=8.0,nota='sin que te digan la clase hay 256 candidatas: minimo 8 preguntas'))
# ------------------------------------------------ Q19: detectar y localizar un cambio
rr=random.Random(19); H4=[sum(1<<i for i in range(12) if (i+1)>>k&1) for k in range(4)]; par=lambda x:x.bit_count()&1
def simula(dd):
    d={}
    for q in (1,3,4,6,12):
        c=a=0
        for _ in range(20000):
            e=dd(); c+=any(e>>j&1 for j in rr.sample(range(12),q)); a+=any(par(e&rr.getrandbits(12)) for _ in range(q))
        d[q]=dict(coordenadas_sueltas=c/20000,sumas_al_azar=a/20000)
    return d
uno=lambda:1<<rr.randrange(12)
varios=lambda:rr.randrange(1,4096)
pon('q19',dict(un_bit=simula(uno),pendiente_nueva_al_azar=simula(varios),
   un_bit_con_la_suma_de_todo='1 pregunta, siempre lo ve' if all(par((1<<i)&4095) for i in range(12)) else '?',
   localizar_un_bit_con_4_sumas=len({tuple(par((1<<i)&h) for h in H4) for i in range(12)}|{(0,0,0,0)})==13,
   consultas_formula=dict(sin=1000*13,con=1000+20*12)))
# ------------------------------------------------ Q23-Q25
src=(O/'iag_q23_q25.py').read_text().split("H=np.array(")[0]; q={}; exec(src,q); H=np.array(list(q['bank']),dtype=np.int16); lab=np.array(list(q['bank'].values())); banco=set(q['bank']); p=17
memo={}
def identifica(target):
    act=np.arange(len(H)); used=()
    camino=()
    while len(act)>1:
        if camino in memo: j=memo[camino]
        else:
            sc=[]
            for j in range(p):
                if j in used: sc.append(-1); continue
                h=np.bincount(H[act,j],minlength=p); pr=h[h>0]/len(act); sc.append(-sum(pr*np.log2(pr)))
            j=int(np.argmax(sc)); memo[camino]=j
        used+=(j,); nue=act[H[act,j]==target[j]]
        if not len(nue): return None,used
        act=nue; camino+=((j,int(target[j])),)
    return act[0],used
rng=np.random.default_rng(23); mal=[];
for _ in range(1500):
    t=H[rng.integers(len(H))].copy(); j=int(rng.integers(p)); t[j]=(t[j]+rng.integers(1,p))%p
    if tuple(t) in banco: continue
    h,u=identifica(t); mal.append((None,len(u)) if h is None else (int((H[h]!=t).sum()),len(u)))
sin=[m for m in mal if m[0] is not None]; e=np.array([m[0] for m in sin]); qd=np.array([p-m[1] for m in sin])
pon('q25',dict(funciones_con_un_punto_cambiado=len(mal),se_delatan_solas=1-len(sin)/len(mal),aceptadas_sin_comprobar=len(sin)/len(mal),fallan_en_un_solo_punto=float((e==1).mean()),
   deteccion={b:float(np.mean([1-comb(int(k-x),min(b,int(k)))/comb(int(k),min(b,int(k))) for x,k in zip(e,qd)]))*len(sin)/len(mal)+1-len(sin)/len(mal) for b in (1,2,4,8,12,16)},cota_preguntas=math.log(len(H),17),hipotesis=len(H),familias={k:int((lab==k).sum()) for k in set(lab)}))
# ------------------------------------------------ Q26: compartir subarboles iguales (hash-consing), sin aprender nada
m={}; exec((O/'iag_q26.py').read_text().split("# Expand the macro")[0],m); ctrl_src=(O/'iag_q26.py').read_text()
r_=m['r']; 
def tree(d): return r_.randrange(4) if not d else (r_.choice(['and','or','xor']),tree(d-1),tree(d-1))
control=[tree(2) for _ in range(100)]; assert sum(map(m['size'],control))==700
def comparte(L):
    D=set()
    def v(t):
        D.add(t)
        if not isinstance(t,int): v(t[1]); v(t[2])
    for t in L: v(t)
    return len(D)
alea=[]
for s in range(20):
    k=dict(m); r2=random.Random(s); P=m['p']; T=[(r2.choice(['and','xor','or']),P,r2.randrange(4)) for _ in range(100)]
    alea.append(sum(m['sz'](m['rewrite'](t,P)) for t in T)+m['size'](P))
pon('q26',dict(ahorro=1-307/900,siempre_307_en_20_semillas=set(alea)=={307},prueba_macro=307,prueba_compartir=comparte(m['test']),prueba_compartir_mas_100_punteros=comparte(m['test'])+100,
   control_macro=707,control_original=700,control_compartir=comparte(control),control_compartir_mas_100_punteros=comparte(control)+100,arboles_distintos_en_prueba=len(set(m['test']))))
# ------------------------------------------------ Q27: ruido y una medida de control
rng=np.random.default_rng(27); n=32; out={}
for sig in (0,1e-6,1e-4,1e-2):
    er=[]; ali=[]; aje=[]
    for _ in range(40):
        Q=np.linalg.qr(rng.normal(size=(n,n)))[0]; A=Q@np.diag(rng.uniform(-2,2,n))@Q.T; Z=rng.normal(size=(n,n))*sig; A=A+(Z+Z.T)/2; U=np.linalg.eigh(A)[1]
        V=np.linalg.qr(rng.normal(size=(n,n)))[0]
        for B,lista in ((Q,ali),(V,aje)):
            C=B@np.diag(rng.normal(size=n))@B.T; d=np.einsum('ij,ij->j',U,C@U)+rng.normal(size=n)*sig; pr=(U*d)@U.T; x=rng.normal(size=n); x/=np.linalg.norm(x)
            lista.append(abs(x@C@x+rng.normal()*sig-x@pr@x))            # UNA medida mas, direccion al azar
            if lista is ali: er.append(np.linalg.norm(pr-C)/np.linalg.norm(C))
    out[str(sig)]=dict(error_relativo_mediano=np.median(er),maximo=max(er),control_1_medida_mismo_dominio_max=max(ali),control_1_medida_otro_dominio_min=min(aje),otro_dominio_mediana=np.median(aje))
pon('q27',out)
# ------------------------------------------------ Q29: ruido, e invariante racional del sistema 'no conservativo'
from scipy.integrate import solve_ivp
q9={}; exec((O/'iag_q29.py').read_text().split("for name,f in systems.items():")[0],q9); sysm=q9['systems']; res={}
for sig in (0,1e-8,1e-6,1e-3):
    rg=np.random.default_rng(29); acep={}
    for nm,ff in sysm.items():
        tj=lambda k:[solve_ivp(ff,[0,.6],rg.uniform(-1,1,2),t_eval=np.linspace(0,.6,25),rtol=1e-11,atol=1e-13).y.T+rg.normal(size=(25,2))*sig for _ in range(k)]
        tr,te=tj(12),tj(12); acep[nm]=None
        for d in range(1,7):
            po=np.array([(i,j) for i,j in product(range(d+1),repeat=2) if 0<i+j<=d]); a=q9['matrix'](tr,po); _,s,v=np.linalg.svd(a,full_matrices=False); err=np.max(np.abs(q9['matrix'](te,po)@v[-1]))
            if s[-1]<1e-8 and err<1e-8: acep[nm]=d; break
    res[str(sig)]=acep
rg=np.random.default_rng(5); desv=[]
for _ in range(20):
    z=solve_ivp(sysm['nonconservative'],[0,.6],rg.uniform(-.9,1,2),t_eval=np.linspace(0,.6,25),rtol=1e-11,atol=1e-13).y.T; I=(z[:,1]+z[:,0]+.5)/(1+z[:,0])**2; desv.append(np.ptp(I)/max(1,abs(I[0])))
pon('q29',dict(grado_aceptado_segun_ruido=res,invariante_racional_del_no_conservativo='(y+x+1/2)/(1+x)^2',variacion_maxima=max(desv)))
(AQUI/'salidas/a6_varios.json').write_text(json.dumps(S,indent=1,default=float))
