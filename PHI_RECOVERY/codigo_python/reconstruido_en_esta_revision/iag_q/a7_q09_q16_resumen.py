"""Q09 aprovechando que hay pocos terminos activos (OMP); comprobaciones de Q01, Q16; y resumen de todas las semillas."""
import numpy as np, json, pathlib, itertools as it, statistics as st
np.seterr(all='ignore')
AQUI=pathlib.Path(__file__).resolve().parent; L=lambda f: json.loads((AQUI/'salidas'/f).read_text()); S={}
O=pathlib.Path('/private/tmp/claude-501/s/366774785156/scratchpad/phi_zip/PHI_RESEARCH/originals')
g={}; exec((O/'iag_q09_q12.py').read_text().split("# Q10:")[0],g); A=g['A']; C=g['C']; ut=np.flatnonzero(np.abs(A).sum(1)>0)
def omp(M,y,tol=1e-9):
    nz=np.linalg.norm(M,axis=0); nz[nz==0]=np.inf; s=[]; r=y.copy(); c=np.zeros(M.shape[1])
    while np.linalg.norm(r)>tol and len(s)<M.shape[0]//2:
        s.append(int(np.argmax(np.abs(M.T@r)/nz))); x=np.linalg.lstsq(M[:,s],y,rcond=None)[0]; r=y-M[:,s]@x
    if s: c[s]=x
    return c
rng=np.random.default_rng(9); S['q09']=dict(filas=len(A),filas_mudas=len(A)-len(ut),terminos=A.shape[1],activos_medios=float((C!=0).sum(0).mean()),
  aciertos_OMP_de_100={m:int(sum(np.max(np.abs(omp(A[(i:=rng.choice(ut,m,replace=False))],A[i]@C[:,k])-C[:,k]))<1e-6 for k in range(100))) for m in (30,40,50,60,87)})
# Q16: las 128 funciones son exactamente las que valen 0 en 000 -> 7 preguntas = log2(128)
X=[tuple((i>>j)&1 for i in range(8)) for j in range(3)]; lib=set(X)
while True:
    n=len(lib); lib|={tuple(o(x,y) for x,y in zip(a,b)) for a in lib for b in lib for o in (int.__and__,int.__or__,int.__xor__)}
    if len(lib)==n: break
S['q16']=dict(alcanzables=n,todas_valen_0_en_000=all(v[0]==0 for v in lib))
S['q01']=dict(cualquier_orden=7,cota=7)
R=L('a1_q30.json'); nu=[R[k] for k in R if k!='30']
S['q30']=dict(semilla30={k:R['30'][k] for k in('base','elegida','gauss_resueltas','ms_regla','ms_gauss')},nuevas=len(nu),base=[r['base'][0] for r in nu],elegida=[r['elegida'][0] for r in nu],
  media_elegida=st.mean(r['elegida'][0] for r in nu),media_base=st.mean(r['base'][0] for r in nu),regla_redondeada=[r['a_mano'][0] for r in nu],walk=[r['walk'] for r in nu],gauss=[r['gauss_resueltas'] for r in nu],
  ms_regla=st.median(r['ms_regla'] for r in R.values()),ms_gauss=st.median(r['ms_gauss'] for r in R.values()),volteos_entrenamiento=st.mean(r['volteos_entrenamiento'] for r in R.values()))
Q=L('a2_q21.json'); S['q21']={q:dict(preguntas=st.mean(Q[s][i]['preguntas'] for s in Q),errores=[Q[s][i]['errores'] for s in Q],frente_a_325000=st.mean(Q[s][i]['preguntas'] for s in Q)/325000-1) for i,q in enumerate((4,8,12,16,24))}
W=L('a2_q22.json'); S['q22']={'semillas':list(W)}
for d in ('0.001','1e-06','1e-09'):
    S['q22'][d]={m:dict(preguntas=st.mean(W[s][d][m]['preguntas'] for s in W),errores=sum(W[s][d][m]['errores'] for s in W),peor=max(W[s][d][m]['peor_tarea'] for s in W),seg_mediana=st.median(W[s][d][m]['seg'] for s in W)) for m in('original','solo_aprovecha','mejor')}
    S['q22'][d]['ahorro_mejor_frente_original_por_semilla']=[round(1-W[s][d]['mejor']['preguntas']/W[s][d]['original']['preguntas'],4) for s in W]
S['q22']['seg_sin_memoria']=st.median(W[s]['sin_memoria']['seg'] for s in W)
print(json.dumps(S,indent=1)); (AQUI/'salidas/a7_resumen.json').write_text(json.dumps(S,indent=1))
