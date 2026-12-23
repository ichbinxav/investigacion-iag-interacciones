import json,numpy as np,math,hashlib,collections,re
from scipy.optimize import milp,LinearConstraint,Bounds
W="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/rondas_05B/"
E='model.embed_tokens.weight';CAP=185236167
B=json.load(open(W+'brazos.json'))['brazos'];C=json.load(open(W+'controles.json'));H=json.load(open(W+'historia.json'))
ms=[json.loads(l) for l in open(W+'mediciones.jsonl')]
db={(x['particion'],x['id']):np.array(x['nll']) for x in ms}
print('etiquetas',collections.Counter(('ctl' if x['etiqueta'].startswith(('control','una_','partida')) else 'ronda',x['particion']) for x in ms),'ids dup',len(ms)-len(db))
a=lambda p:{k:np.array(v,np.int8) for k,v in p.items()}
A={k:a(v['bits']) for k,v in B.items()}
ID=lambda p:hashlib.sha256(b''.join(n.encode()+p[n].tobytes() for n in sorted(p))).hexdigest()[:16]
print('ids ok',all(ID(A[k])==B[k]['id'] for k in A))
T={k:len(v) for k,v in A['partida'].items()}
plan=json.load(open(W+'mps/plan.json'));G={k:v for k,v in plan['grupos'].items() if k!='embed'}
z=np.load(W+'mps/escalas.npz');col={n:len(z[n]) for n in z.files};R={n:np.array([t[1] for t in v]) for n,v in plan['plan'].items()}
pay=lambda p:sum(int((R[n]*(col[n]//128)*16*p[n].astype(int)).sum()) for n in p)
off=185250503-pay(A['partida']);by=lambda p:pay(p)+off
def mv(p,ch):
    q=dict(p)
    for k,d in ch.items():
        for n in G[k]: q[n]=np.clip(p[n].astype(int)+d,2,6).astype(np.int8)
    return q
def ks(op,cap):
    V=[(k,o) for k in sorted(op) for o in op[k]];c=np.array([o[1] for k,o in V]);b=np.array([o[2]/2048 for k,o in V]);g=sorted(op)
    M=np.zeros((len(g)+1,len(V)));M[0]=b
    for j,(k,o) in enumerate(V):M[1+g.index(k),j]=1
    r=milp(c,constraints=LinearConstraint(M,-np.inf,np.r_[cap//2048,np.ones(len(g))]),integrality=np.ones(len(V)),bounds=Bounds(0,1),options=dict(mip_rel_gap=0,time_limit=20))
    return {k:o[0] for (k,o),x in zip(V,r.x) if x>.5},float(c@np.round(r.x))
p0=A['partida'];n0=db['calibracion',ID(p0)];m={}
for k in G:
    seen=set()
    for d in (-1,1,2,3,-2):
        if d==3 and k.endswith('mlp'):continue
        q=mv(p0,{k:d});i=ID(q)
        if i==ID(p0) or i in seen:continue
        seen.add(i);x=db['calibracion',i]-n0;m[k,d]=(x.mean(),x.std(ddof=1)/8,by(q)-by(p0))
print('medidas ctl',len(m),'coinciden',all(abs(m[tuple([s.split()[0],int(s.split()[1])])][0]-v[0])<1e-12 for s,v in C['medidas'].items()))
fac={1:1,2:1.25,3:1.3125,-1:1,-2:5}
ops={'una_ronda_nueva':{k:[(d,*m[k,d][::2]) for d in(-1,1) if (k,d) in m] for k in G},'una_pasada_extrapolada':{k:[(d,m[k,int(np.sign(d))][0]*fac[d],m[k,d][2]) for d in(-2,-1,1,2,3) if (k,d) in m and (k,int(np.sign(d))) in m] for k in G},'una_pasada_medida':{k:[(d,*m[k,d][::2]) for d in(-2,-1,1,2,3) if (k,d) in m] for k in G}}
for nom,o in ops.items():
    ch,v=ks(o,CAP-by(p0));P=C['planes'][nom];q=mv(p0,ch);print(nom,'milp',round(v,6),'dp',round(P['suma'],6),'mismo',ch==P['cambios'],'bytes',by(q),'<=cap',by(q)<=CAP)
# control prudente (no medido)
o={k:[(d,m[k,d][0]+m[k,d][1],m[k,d][2]) for d in(-2,-1,1,2,3) if (k,d) in m] for k in G};ch,v=ks(o,CAP-by(p0));q=mv(p0,ch);print('control medido con regla prudente: medido?',('calibracion',ID(q)) in db,'dif con control',{k:(ch.get(k,0),C['planes']['una_pasada_medida']['cambios'].get(k,0)) for k in G if ch.get(k,0)!=C['planes']['una_pasada_medida']['cambios'].get(k,0)})
# replay rondas
p=A['sencillo'];pend=set(G);M={};bv=db['validacion',ID(p)];ep=None
bl=lambda k:int(k[1:3])
def ic(d):
    r=np.random.default_rng(7);q=np.concatenate([d[r.integers(0,len(d),(1000,len(d)))].mean(1) for _ in range(20)]);return [d.mean(),*np.quantile(q,[.025,.975])]
pc=lambda z:round(100*(math.exp(z)-1),3)
for h in H:
    r=h['ronda'];n=db['calibracion',ID(p)]
    for k in pend:
        for d in(-1,1):
            i=ID(mv(p,{k:d}))
            if i==ID(p):M.pop((k,d),None);continue
            x=db['calibracion',i]-n;M[k,d]=(x.mean(),x.std(ddof=1)/8,r)
    fres=all(v[2]==r for v in M.values());cand=[]
    for w in(0,1):
        o={k:[(d,M[k,d][0]+w*M[k,d][1],by(mv(p,{k:d}))-by(p)) for d in(-1,1) if (k,d) in M and ID(mv(p,{k:d}))!=ID(p)] for k in G}
        cand.append(ks(o,CAP-by(p))[0])
    re_=[(db['calibracion',ID(mv(p,c))]-n).mean() if ('calibracion',ID(mv(p,c))) in db else None for c in cand]
    j=['completa','prudente'].index(h['elegido']);ch=h['candidatos'][j]['cambios'];q=mv(p,ch);v=db['validacion',ID(q)];iv=ic(v-bv);ok=iv[2]<0
    print('R',r,'frescos',fres,h['frescos'],'milp=dp',[c==x['cambios'] for c,x in zip(cand,h['candidatos'])],'real',re_,'eleg',h['elegido'],'bytes',by(q),by(q)<=CAP,'val',[pc(z) for z in iv],'acept',ok,h['aceptada'],ch)
    if not ok: pend=set(G);continue
    t={bl(k) for k in ch};pend={k for k in G if any(abs(bl(k)-b)<=1 for b in t)};p=q;bv=v
print('final',ID(p)==B['rondas']['id'])
for k in A:
    c=db.get(('calibracion',ID(A[k])));v=db.get(('validacion',ID(A[k])));print(k,'cal',None if c is None else round(math.exp(c.mean()),3),'val',None if v is None else round(math.exp(v.mean()),3))
f=A['rondas'];fuera=[];s=0
for k in G:
    o=[d for d in(-2,-1,0,1,2,3) if (d==0 or (k,d) in m) and all((mv(p0,{k:d})[n]==f[n]).all() for n in G[k])]
    if not o:fuera.append(k)
    elif o[0]:s+=m[k,o[0]][0]
print('grupos del final fuera del menu del control:',fuera,'suma del resto',s)
cm=C['planes']['una_pasada_medida'];cc=db['calibracion',ID(A['rondas'])]-db['calibracion',ID(A['una_pasada_medida'])];print('final vs control en calib',pc(cc.mean()));vv=db['validacion',ID(A['rondas'])]-db['validacion',ID(A['una_pasada_medida'])];print('en valid',[pc(x) for x in ic(vv)])
print('real/suma',{k:round(v['real']/v['suma'],3) for k,v in C['planes'].items()})
