"""EXL3 emulado y nuestra rejilla contra el MISMO suelo ponderado, cuatro matrices, 128 filas. H fit para codificar, H res para juzgar.
Ademas, coste ideal de usar una H ajena, y regla de la mitad con Wishart."""
import sys,time,json,numpy as np;from concurrent.futures import ThreadPoolExecutor
t0=time.time();S='../compresion_suelo/espectro.py';src=open(S).read().split("nom={")[0].replace("open('espectro.jsonl','a')","open('suelo.jsonl','a')").replace('__file__','S');exec(src)
sys.path.insert(0,str(V/'lib'));sys.path.insert(0,str(B/'exl3_05B/revision/nuestro'));import vq,metodos as mt,emula as X
X.PO=ThreadPoolExecutor(1);TB=dict(np.load(V/'datos/tablas.npz'))
def ideal(G,Hr,l):  # ½log2 de la perdida ideal a tasa alta con error ~ G^-1, frente a la optima
    K=np.linalg.cholesky(G);Z=np.linalg.solve(K,Hr);return .5*np.log2(np.trace(np.linalg.solve(K.T,Z))/len(G))+np.log2(np.diag(K)).mean()-.5*np.log2(l).mean()
print('== regla de la mitad, Wishart n=48');g=np.random.default_rng(3)
for T in(192,480,2400):
    q=[]
    for _ in range(60):
        A,C_=[(lambda z:z.T@z/T)(g.standard_normal((T,48))) for _ in range(2)];l=np.linalg.eigvalsh(C_);q.append((ideal(A,C_,l),ideal(np.eye(48),C_,l)))
    a,b=np.mean(q,0);print('T/n',T/48,'H ajena finita %.4f, calibracion infinita %.4f, fraccion recuperable %.2f'%(a,b,1-b/a),flush=True)
NM={'L12.v_proj':'model.layers.12.self_attn.v_proj.weight','L23.up_proj':'model.layers.23.mlp.up_proj.weight','L0.q_proj':'model.layers.0.self_attn.q_proj.weight','L23.o_proj':'model.layers.23.self_attn.o_proj.weight'}
HH={k:(H(k,'fit'),H(k,'res')) for k in NM}
for k,(Hf,Hr) in HH.items():
    C=len(Hr);I=np.eye(C);l=np.linalg.eigvalsh(Hr);l=np.maximum(l,l.max()*1e-13);a=lambda M,s:M+s*np.trace(M)/C*I
    print(k,'coste ideal bits: H fit %.3f, H del examen %.3f'%(ideal(a(Hf,.01),Hr,l),ideal(a(Hr,.01),Hr,l)),round(time.time()-t0),flush=True)
for b in(3,4):
  for k,n in NM.items():
    if time.time()-t0>50:print('sin tiempo',b,k);continue
    Hf,Hr=HH[k];W=np.ascontiguousarray(st.get_tensor(n).float().numpy()[:128]);R,C=W.shape;s2=float(np.square(W,dtype='f8').mean());l=np.linalg.eigvalsh(Hr);l=np.maximum(l,l.max()*1e-13);e=l/l.mean();Hd=Hf+.01*np.trace(Hf)/C*np.eye(C)
    def marg(Y):E_=(W-Y).astype('f8');D=float(np.einsum('ij,jk,ik->',E_,Hr,E_,optimize=True))/(R*s2*np.trace(Hr));return b-agua(e,D),float(np.square(E_).mean()/s2)
    t1=time.time();x=marg(X.convierte(W,Hf,b)[0]);tx=time.time()-t1;U,Q=mt.rota2(R,C);Wt=vq.f4(U@W@Q.T);Ht=Q.astype('f8')@Hd@Q.T;Ht=(Ht+Ht.T)/2;s0=float(Wt.std());T=TB.get(f'b{b}_v6_r1')
    if T is None:print('sin tabla',b);o=(float('nan'),)*2
    else:
        def q(Z):z=vq.f4((Z/s0).reshape(-1,128));return vq.fija(z,b,6,1,T,1,sc=1.,rec=True)[2].reshape(Z.shape)*s0
        o=marg(U.T@mt.ldlq(Wt,Ht,q,8,amort=0.)@Q)
    r=dict(matriz=k,b=b,filas=R,exl3=x[0],nuestro=o[0],ecm_exl3=x[1],ecm_nuestro=o[1],seg=tx);r={a:round(float(c),4) if not isinstance(c,(str,int)) else c for a,c in r.items()};print(r,round(time.time()-t0),flush=True);F.write(json.dumps(r)+'\n');F.flush()
