# Fase 1: seis matrices. Error de pesos y error ponderado con H RESERVADA. Uso: fase1.py matriz bits parte(rep|ajuste)
import sys,time,json,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'lib'))
from comun import *; import vq,metodos as mt; from safetensors import safe_open
i,b,parte=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3].split(','); n=FASE1[i]
ST=safe_open(str(MODELO/'model.safetensors'),framework='pt'); lee=lambda n:ST.get_tensor(n).float().numpy()
W=vq.f4(lee(n));R,C=W.shape;dg=np.load(V/'datos/diag.npz');h=dg[n+'|fit'].astype('f4')
HM={}
if 'down_proj' in n:
    import flujo; HM,_,_x=flujo.pasa([n],hasta=int(n.split('.')[2]),log=lambda *a:print(*a,flush=True)); del _x
def cargaH(f):
    if HM: return vq.f4(HM[n,f])
    z=np.load(V/f'datos/H_{corta(n)}_{f}.npz');d=z['d'].astype('f4');c=z['c'].astype('f4');return vq.f4((c+c.T)/2*d[:,None]*d[None])
Hr=cargaH('res'); den=float(((W@Hr)*W).sum()); w2=float((W**2).sum())
sc=np.sqrt(h/1+1e-12);sc/=max(float(np.median(sc)),1e-8);sc=np.clip(sc,.25,4).astype('f2').astype('f4') # igualacion del proyecto
TB=dict(np.load(V/'datos/tablas.npz')); GS=json.load(open(V/'out/gauss.json')); e8=[r for r in GS if r['b']==b and r['metodo']=='E8P escala fija'][0]
cont=R*C//128*(16*b+2); F=open(V/'out/fase1.jsonl','a')
def anota(met,Y,by,t0,**k):
    E=W-Y;r=dict(matriz=corta(n),forma=[R,C],b=b,metodo=met,bytes=int(by),bits_peso=by*8/(R*C),limite_codec=cont,limite_codec_diag=cont+2*C,err_rel=float(np.sqrt((E**2).sum()/w2)),ecm_rel=float((E**2).sum()/w2),pond_res=float(((E@Hr)*E).sum()/den),seg=round(time.time()-t0,1),**k)
    F.write(json.dumps(r)+'\n');F.flush();print(f"{r['matriz']:14s} b{b} {met:40s} bytes {by:9.0f} ({r['bits_peso']:.3f}) ecm {r['ecm_rel']:.5f} pond {r['pond_res']:.5f} {r['seg']}s",flush=True)
T4=vq.tabla_tcq(b,2)
def global_(q,WW): # Hadamard por filas y columnas + una escala por matriz
    U,Q=mt.rota2(R,C);Z=vq.f4(U@WW@Q.T);s=float(Z.std());return vq.f4(U.T@(q(Z/s)*s)@Q)
esc=np.sqrt((lambda t:t)(1.0))
def rej_fija(v,r,T,cola=1):
    def q(Z):
        best=None
        for s in ((.92,.96,1.,1.04) if v==2 else (1.,)):
            e,_,y=vq.fija(Z,b,v,r,T,cola,sc=s,rec=True)
            if best is None or e<best[0]:best=(e,y)
        return best[1]
    return q
if 'rep' in parte:
    t=time.time();anota('codec actual',vq.rejilla(W,b,2,1,T4),cont,t)
    t=time.time();anota('codec actual + diag',vq.rejilla(W*sc,b,2,1,T4)/sc,cont+2*C,t)
    for v,r in ((2,1),(3,1),(4,1),(6,1),(8,1))+(((6,2),) if b==2 else ()):
        t=time.time();anota(f'rejilla {1<<v} est. r={r} tabla aprendida + diag',vq.rejilla(W*sc,b,v,r,TB[f'b{b}_v{v}_r{r}'],cola=1)/sc,cont+2*C,t)
    for v in (3,4,6):
        t=time.time();anota(f'TCQ {1<<v} est. tabla actual + diag',vq.rejilla(W*sc,b,v,1,vq.tabla_tcq(b,v),cola=1)/sc,cont+2*C,t)
    et=b-1;t=time.time();anota('E8P en contenedor del codec + diag',vq.e8_grupo(W*sc,et,e8['rel'],e8['sc'])/sc,cont+2*C,t)
    t=time.time();anota('QuIP# E8P: Hadamard doble, escala unica',global_(lambda Z:vq.e8_plano(Z,et,e8['rel'],e8['sc']),W),R*C*b/8+4,t)
    t=time.time();anota('QuIP# E8P doble + diag',global_(lambda Z:vq.e8_plano(Z,et,e8['rel'],e8['sc']),W*sc)/sc,R*C*b/8+4+2*C,t)
    t=time.time();anota('rejilla 64 est. doble, escala unica + diag',global_(rej_fija(6,1,TB[f'b{b}_v6_r1']),W*sc)/sc,R*C*b/8+4+2*C,t)
    M=b;fm=1100;t=time.time();CB,o,seg,hist=mt.aqlm([(W,h)],M,1,filas_max=fm);cod,s=o[0]
    np.savez(V/f'out/aqlm_{corta(n)}_b{b}.npz',CB=CB.astype('f2'),cod=cod,s=s.astype('f2'),seg=seg) if R*C<1e6 else None
    anota(f'AQLM {M}x256 propio (peso diagonal)',mt.recon(cod,CB,seg,s),mt.bytes_aqlm(R,C,M,1),t,iter=len(hist),cabe=mt.bytes_aqlm(R,C,M,1)<=cont+2*C)
    libre=cont+2*C-R*C//8*M-2*R;ns=min(libre//(M*4096),C//8)
    if ns>1:
        ns=int(ns);t=time.time();CB,o,seg,hist=mt.aqlm([(W,h)],M,ns,filas_max=fm if C<2000 else None,it=15);anota(f'AQLM {M}x256, {ns} juegos por tramo de columnas',mt.recon(o[0][0],CB,seg,o[0][1]),mt.bytes_aqlm(R,C,M,ns),t)
    if R==128:
        t=time.time();ns_=[n.replace('.12.',f'.{l}.') for l in range(24)];mats=[(vq.f4(lee(x)),dg[x+'|fit'].astype('f4')) for x in ns_]
        CB,o,seg,hist=mt.aqlm(mats,M,1);np.savez(V/f'out/aqlmc_{corta(n)}_b{b}.npz',CB=CB.astype('f2'),cod=o[12][0],s=o[12][1].astype('f2'),seg=seg)
        anota(f'AQLM {M}x256 compartido por 24 capas',mt.recon(o[12][0],CB,seg,o[12][1]),mt.bytes_aqlm(R,C,M,1,24),t,cabe=mt.bytes_aqlm(R,C,M,1,24)<=cont+2*C)
if 'ajuste' in parte:
    Hf=cargaH('fit');Hf=vq.f4(Hf+np.eye(C,dtype='f4')*.01*np.trace(Hf)/C);M=b;et=b-1
    U,Q=mt.rota2(R,C);Wt=vq.f4(U@W@Q.T);Ht=vq.f4(Q@Hf@Q.T);Ht=(Ht+Ht.T)/2;s0=float(Wt.std())
    def ley(q,nom,**k):
        t=time.time();m=None
        for mul in (1.,):
            Y=mt.ldlq(Wt,Ht,lambda X:q(X/s0)*s0,8,amort=0.);anota(nom,vq.f4(U.T@Y@Q),R*C*b/8+4,t,**k)
    ley(lambda X:vq.e8_plano(X,et,e8['rel'],e8['sc']),'QuIP# E8P + BlockLDLQ')
    def rj(v,T,s):
        def q(X): # bloque 16 filas x 8 columnas = secuencia de 128, como Tx x Ty de QTIP
            Z=vq.f4(X.reshape(-1,128));_,_,y=vq.fija(Z,b,v,1,T,1,sc=s,rec=True);return y.reshape(X.shape)
        return q
    ley(rj(2,T4,.96),'control: rejilla actual 4 est. + BlockLDLQ');ley(rj(6,TB[f'b{b}_v6_r1'],1.),'rejilla 64 est. + BlockLDLQ (estilo QTIP)')
    if C<2000:
        z=V/f'out/aqlm_{corta(n)}_b{b}.npz';fm=1100
        if z.exists():z=np.load(z);CB,cod,s,seg=z['CB'].astype('f4'),z['cod'].copy(),z['s'].astype('f4'),z['seg']
        else:CB,o,seg,_=mt.aqlm([(W,h)],M,1,filas_max=fm);cod,s=o[0]
    else:CB,o,seg,_=mt.aqlm([(W,h)],M,1,filas_max=300);cod,s=o[0]
    t=time.time();(e,CB2,cod2,s2),hist=mt.aqlm_H(W,Hf,CB,cod.copy(),s,seg,rondas=6);anota(f'AQLM {M}x256 propio + H completa',mt.recon(cod2,CB2,seg,s2),mt.bytes_aqlm(R,C,M,1),t,hist=hist,cabe=mt.bytes_aqlm(R,C,M,1)<=cont+2*C)
    if R==128:
        z=np.load(V/f'out/aqlmc_{corta(n)}_b{b}.npz');CB,cod,s=z['CB'].astype('f4'),z['cod'].copy(),z['s'].astype('f4');t=time.time();Y=vq.f4(mt.recon(cod,CB,z['seg'],s))
        sg=np.ascontiguousarray(z['seg'],'i4');CB=vq.f4(CB);s=vq.f4(s);vq.L.aq_H(W.ctypes.data,Y.ctypes.data,s.ctypes.data,R,C,Hf.ctypes.data,M,CB.ctypes.data,sg.ctypes.data,8,1,5,cod.ctypes.data)
        anota(f'AQLM {M}x256 compartido + H completa (solo codigos)',Y,mt.bytes_aqlm(R,C,M,1,24),t)
