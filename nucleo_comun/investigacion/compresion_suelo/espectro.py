"""Con las H guardadas: suelo con H conocida, suelo de libro gaussiano ciego, y sitio donde queda el codec real (64 estados + LDLQ, H fit) juzgado con H res."""
import numpy as np,json,re,pathlib,time
from safetensors import safe_open
from scipy.optimize import brentq,minimize_scalar
t0=time.time();B=pathlib.Path(__file__).resolve().parents[3];V=B/'vectores_05B';M='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/model.safetensors'
st=safe_open(M,framework='pt');F=open('espectro.jsonl','a')
def H(n,f):z=np.load(V/f'datos/H_{n}_{f}.npz');d=z['d'].astype('f8');c=z['c'].astype('f8');return (c+c.T)/2*d[:,None]*d[None]
def agua(l,D): # bits/peso con H conocida, fuente N(0,1), D=media lam*err
    th=brentq(lambda t:np.minimum(l,t).mean()-D,1e-300,l.max());return .5*np.log2(np.maximum(l/th,1)).mean()
def ciego(l,D): # libro iid N(0,s2), decodificador sin H; minimiza en s2
    def R(s2):
        def par(lb):
            v=1/(1/s2+2*np.exp(lb)*l);a=2*np.exp(lb)*l*v
            return (l*((1-a)**2+v)).mean(),(.5*np.log2(s2/v)+.5/np.log(2)*(v/s2-1+a*a/s2)).mean()
        f=lambda lb:np.log(par(lb)[0]/D)
        try:lb=brentq(f,-40-np.log(l.mean()),60-np.log(l.mean()))
        except ValueError:return 99.
        return par(lb)[1]
    r=minimize_scalar(R,bounds=(.02,1.5),method='bounded');return r.fun,r.x
def had(C):
    from scipy.linalg import hadamard
    B_=hadamard(128)/128**.5;Q=np.kron(np.eye(C//128),B_);s=np.random.default_rng(7).choice([-1,1],C);return Q*s
def amgm(H,bl):
    K=np.linalg.cholesky(H[::1,::1]);n=len(H)
    d=np.array([np.square(K[c:c+bl,c:c+bl]).sum() for c in range(0,n,bl)]).sum()/n
    return .5*np.log2(d/np.exp(2*np.log(np.diag(K)).mean()))
nom={'L0.q_proj':('model.layers.0.self_attn.q_proj.weight',0),'L12.v_proj':('model.layers.12.self_attn.v_proj.weight',2),'L23.o_proj':('model.layers.23.self_attn.o_proj.weight',4),'L23.up_proj':('model.layers.23.mlp.up_proj.weight',5)}
for k,(n,i) in nom.items():
    W=st.get_tensor(n).float().numpy().astype('f8');s2=np.square(W).mean();Hr=H(k,'res');Hf=H(k,'fit');C=len(Hr);den=np.einsum('ij,jk,ik->',W,Hr,W,optimize=True)
    l=np.linalg.eigvalsh(Hr);l=np.maximum(l,l.max()*1e-13);e=l/l.mean();kap=den/(len(W)*s2*np.trace(Hr));Q=had(C);Hd=Hf+.01*np.trace(Hf)/C*np.eye(C);HQ=Q@Hd@Q.T
    r=dict(matriz=k,forma=W.shape,kappa=kap,cond=float(l.max()/l.min()),media_geo=float(np.exp(np.log(e).mean())),AMGM_bits_natural=amgm(Hd,1),AMGM_bits_hadamard=amgm(HQ,1),AMGM_bits_bloque8=amgm(HQ,8))
    ld=np.linalg.eigvalsh(Hd);r['cos_diag_bits']=.5*np.log2(np.trace(Hd)/C/np.exp(np.log(ld).mean()))
    for b in(2,3):
        tx=(V/f'out/aj_{i}_{b}.log').read_text();p=float(re.search(r'rejilla 64 est.*pond ([\d.]+)',tx)[1]);D=p*kap
        a=agua(e,D);c,x=ciego(e,D);r[f'b{b}']=dict(pond=p,suelo_H_conocida=a,suelo_libro_ciego=c,s2_opt=x,margen_conocida=b-a,margen_ciego=b-c,direcciones_a_cero=float((e<brentq(lambda t:np.minimum(e,t).mean()-D,1e-300,e.max())).mean()))
    print(json.dumps(r,indent=1),round(time.time()-t0),flush=True);F.write(json.dumps(r)+'\n');F.flush()
