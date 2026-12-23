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
# Control anadido DESPUES de ver L0.q_proj a 2 bits: la igualacion del proyecto recorta a [.25,4]; aqui sin recorte (FP16), mismos bytes
s2_=np.sqrt(h+1e-12);s2_/=max(float(np.median(s2_)),1e-8);s2_=np.clip(s2_,1/64,64).astype('f2').astype('f4')
t=time.time();anota('codec actual + diag SIN recorte',vq.rejilla(W*s2_,b,2,1,T4)/s2_,cont+2*C,t)
t=time.time();anota('rejilla 64 est. r=1 tabla aprendida + diag SIN recorte',vq.rejilla(W*s2_,b,6,1,TB[f'b{b}_v6_r1'],cola=1)/s2_,cont+2*C,t)
t=time.time();anota('rejilla 256 est. r=1 tabla aprendida + diag SIN recorte',vq.rejilla(W*s2_,b,8,1,TB[f'b{b}_v8_r1'],cola=1)/s2_,cont+2*C,t)
t=time.time();anota('codec actual SIN Hadamard + diag',vq.rejilla(W*sc,b,2,1,T4,rota=0)/sc,cont+2*C,t)
t=time.time();anota('rejilla 64 est. SIN Hadamard + diag',vq.rejilla(W*sc,b,6,1,TB[f'b{b}_v6_r1'],cola=1,rota=0)/sc,cont+2*C,t)
t=time.time();anota('codec actual SIN Hadamard, diag SIN recorte',vq.rejilla(W*s2_,b,2,1,T4,rota=0)/s2_,cont+2*C,t)
t=time.time();anota('E8P en contenedor del codec + diag SIN recorte',vq.e8_grupo(W*s2_,b-1,e8['rel'],e8['sc'])/s2_,cont+2*C,t)
print('max/mediana de la igualacion',float(s2_.max()),'columnas recortadas',int(((s2_>4)|(s2_<.25)).sum()),'de',C)
