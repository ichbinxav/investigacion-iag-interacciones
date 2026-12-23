"""Cuanto se apartan los pesos reales de la gaussiana iid, en bits/peso (tasa alta). Todo juzgado en filas no usadas para ajustar."""
import numpy as np,json,time
from safetensors import safe_open
t0=time.time();M='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/model.safetensors';st=safe_open(M,framework='pt');F=open('pesos.jsonl','a');g=np.random.default_rng(5)
def lg(X,s2):return (.5*np.log2(2*np.pi*s2)+X*X/(2*s2)*np.log2(np.e)).mean()
for L in(0,6,12,18,23):
  for p in('mlp.gate_proj','mlp.up_proj','mlp.down_proj','self_attn.q_proj','self_attn.o_proj'):
    W=st.get_tensor(f'model.layers.{L}.{p}.weight').float().numpy().astype('f8')
    if W.shape[0]<W.shape[1]:W=W.T
    m,n=W.shape;o=g.permutation(m);A,Bb=W[o[:m//2]],W[o[m//2:]];s2=(A**2).mean();b0=lg(Bb,s2)
    sc=(A**2).mean(0);b1=lg(Bb,sc)  # escala por columna
    X=Bb/np.sqrt(sc);r=np.sqrt((X**2).mean(1,keepdims=True));Xr=X/r;b2=b1+np.log2(r).mean()+(lg(Xr,1.)-lg(X,1.)) # escala por fila (sin contar 16/n)
    # forma: histograma ajustado en una mitad, juzgado en la otra
    YA=(A/np.sqrt(sc));YA/=np.sqrt((YA**2).mean(1,keepdims=True));ed=np.linspace(-8,8,321);h=np.histogram(np.clip(YA,-7.99,7.99),ed)[0]+.5;q=h/h.sum()/.05
    ix=np.clip(((np.clip(Xr,-7.99,7.99)+8)/.05).astype(int),0,319);b3=b2+(-np.log2(q[ix]).mean()-lg(Xr,1.))
    r_=dict(capa=L,m=p,forma=[m,n],col=b0-b1,fila=b1-b2,forma_marginal=b2-b3,curtosis=float((Xr**4).mean()))
    if m>=1.9*n:
        best=None
        for sh in(.05,.1,.2,.4):
            S=(1-sh)*(YA.T@YA/len(YA))+sh*np.eye(n);w,U=np.linalg.eigh(S);v=lg(Xr@U,w);best=min(best or(9,0),(v,sh))
        r_.update(cov_extra=lg(Xr,1.)-best[0],shrink=best[1],coste_cov=(n+1)/(2*m)*.5*np.log2(m))
    r_={k:(round(float(v),4) if isinstance(v,(float,np.floating)) else v) for k,v in r_.items()};print(r_,round(time.time()-t0),flush=True);F.write(json.dumps(r_)+'\n');F.flush()
