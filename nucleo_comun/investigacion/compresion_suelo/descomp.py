"""De donde sale la distancia al suelo: H de calibracion o H exacta, pesos reales o gaussianos, amortiguacion. Misma rejilla de 64 estados + LDLQ (bloque 16x8), juzgado con H res."""
import sys;src=open('espectro.py').read().split("nom={")[0].replace("espectro.jsonl","descomp.jsonl");exec(src)
sys.path.insert(0,str(V/'lib'));import vq,metodos as mt
TB=dict(np.load(V/'datos/tablas.npz'));g=np.random.default_rng(12)
for k,n in (('L12.v_proj','model.layers.12.self_attn.v_proj.weight'),('L23.o_proj','model.layers.23.self_attn.o_proj.weight'),('L0.q_proj','model.layers.0.self_attn.q_proj.weight'),('L23.up_proj','model.layers.23.mlp.up_proj.weight')):
    W0=st.get_tensor(n).float().numpy()[:896];Hr=H(k,'res');Hf=H(k,'fit');R,C=W0.shape;U,Q=mt.rota2(R,C);l=np.linalg.eigvalsh(Hr);l=np.maximum(l,l.max()*1e-13);e=l/l.mean();I_=np.eye(C)
    for fu in('real','gauss'):
        W=W0 if fu=='real' else (g.standard_normal((R,C))*W0.std()).astype('f');s2=float(np.square(W,dtype='f8').mean())
        for b in(2,3):
            for nh,Hu,am in(('fit',Hf,.01),('fit',Hf,.001),('exacta',Hr,.01),('exacta',Hr,.0003)):
                Hd=Hu+am*np.trace(Hu)/C*I_;Wt=vq.f4(U@W@Q.T);Ht=Q.astype('f8')@Hd@Q.T;Ht=(Ht+Ht.T)/2;s0=float(Wt.std());T=TB[f'b{b}_v6_r1']
                def q(X):Z=vq.f4((X/s0).reshape(-1,128));return vq.fija(Z,b,6,1,T,1,sc=1.,rec=True)[2].reshape(X.shape)*s0
                Y=mt.ldlq(Wt,Ht,q,8,amort=0.);E_=(W-U.T@Y@Q).astype('f8');D=float(np.einsum('ij,jk,ik->',E_,Hr,E_,optimize=True))/(R*s2*np.trace(Hr))
                r=dict(matriz=k,pesos=fu,b=b,H=nh,amort=am,D=D,ecm=float(np.square(E_).mean()/s2),margen=b-agua(e,D),margen_ciego=b-ciego(e,D)[0]);print({a:(round(c,4) if isinstance(c,float) else c) for a,c in r.items()},round(time.time()-t0),flush=True);F.write(json.dumps(r)+'\n');F.flush()
