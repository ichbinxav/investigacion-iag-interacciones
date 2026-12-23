# Una matriz: error ponderado (H reservada) con varias semillas de signos del Hadamard y tablas original / FP16 / nueva.
# Uso: mide.py RAIZ TMP matriz(0,1,2,4,5) b segundos ; reanudable. Mismo contenedor, mismos bytes por matriz.
import sys,time,json,pathlib,struct,numpy as np
R,P,i,b,seg=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5])
sys.path.insert(0,str(P/'lib'));import vq;vq.L.hilos(1);V=R/'vectores_05B'
M=pathlib.Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/model.safetensors')
N=['model.layers.0.self_attn.q_proj.weight','model.layers.0.mlp.gate_proj.weight','model.layers.12.self_attn.v_proj.weight','','model.layers.23.self_attn.o_proj.weight','model.layers.23.mlp.up_proj.weight'][i]
c=N.split('.');corta=f'L{c[2]}.{c[4]}';t0=time.time()
with open(M,'rb') as f:
    n=struct.unpack('<Q',f.read(8))[0];h=json.loads(f.read(n));a,e=h[N]['data_offsets'];f.seek(8+n+a);W=vq.f4((np.frombuffer(f.read(e-a),'<u2').astype('<u4')<<16).view('<f4').reshape(h[N]['shape']))
z=np.load(V/f'datos/H_{corta}_res.npz');d=z['d'].astype('f4');q=z['c'].astype('f4');H=(q+q.T)/2*d[:,None]*d[None];den=float(((W@H)*W).sum())
g=np.load(V/'datos/diag.npz')[N+'|fit'];sc=np.sqrt(g+1e-12);sc/=max(float(np.median(sc)),1e-8);sc=np.clip(sc,.25,4).astype('f2').astype('f4');so=np.sqrt(np.sqrt(g+1e-12))/np.sqrt(np.sqrt(np.square(W,dtype='f8').mean(0)+1e-20));so/=max(float(np.median(so)),1e-8);so=np.clip(so,.25,4).astype('f2').astype('f4') # regla 'optima' de compensacion_05B
if W.shape[0]>1000: W=W[:1200];den=float(((W@H)*W).sum())
TB=np.load(V/'datos/tablas.npz');sal=P/'mide.jsonl';ya={(r['m'],r['b'],r['s'],r['q']) for r in map(json.loads,open(sal))} if sal.exists() else set()
nv=lambda v:np.load(P/f'b{b}_v{v}_r1.npz')['T'].astype('f2').astype('f4')
tab={'codec':(2,vq.tabla_tcq(b,2),0)}
for v in (6,8):T=TB[f'b{b}_v{v}_r1'];tab[f'rej{1<<v}']=(v,T,1);tab[f'rej{1<<v}_fp16']=(v,T.astype('f2').astype('f4'),1);tab[f'rej{1<<v}_nueva']=(v,nv(v),1)
for q in ('codec','rej64','rej256','rej64_nueva','rej256_nueva'):tab[q+'+escala']=tab[q]
ult=0
for s in range(8):
    sg=np.random.default_rng(19 if s==0 else 5000+s).choice([-1,1],128).astype('f');vq.SIGN=vq.f4(sg)
    for k,(v,T,col) in tab.items():
        if (corta,b,s,k) in ya or (k.endswith('fp16') and s>0):continue
        if time.time()-t0+ult>seg:sys.exit(0)
        t=time.time();S=so if k.endswith('+escala') else sc;E=W-vq.rejilla(vq.f4(W*S),b,v,1,T,cola=col)/S;ult=time.time()-t
        with open(sal,'a') as f:f.write(json.dumps(dict(m=corta,b=b,s=s,q=k,pond=float(((E@H)*E).sum()/den),ecm=float((E**2).sum()/(W**2).sum())))+'\n')
sys.exit(3)
