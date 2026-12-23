import sys, math, json, itertools, time, random
from math import comb, log2
t0=time.time(); sal=open('resultados.jsonl','w')
def g(**k): s=json.dumps(k,ensure_ascii=False); print(s,flush=True); sal.write(s+'\n'); sal.flush()
# 4a, 4b: exactos
g(que='603_bytes',bits=round(log2(comb(10999,999)),1),bytes=round(log2(comb(10999,999))/8,1))
pr=[.8,.1,.1]
for c in (2,1):
    m=z=0
    for a in range(3):
        for b in range(3):
            p=pr[a]*pr[b]; z+=p*((a>0)+(b>0)); h=[x for x in (a,b) if x>1]
            L=sum(h); U=L+(2-len(h)); m+=p*(len(h)+(c*(2-len(h)) if L<=2<U else 0))
    g(que='margenes_vs_no_ceros',coste_consulta=c,margenes=round(m,4),no_ceros=round(z,4))
# 4c: un solo dato (el percentil) decide para todo L; listas pequeñas, todas; regla: a lo sumo k valores pasan de L
mal=tot=0
for n in range(1,6):
    for x in itertools.combinations_with_replacement(range(5),n):
        for k in range(n):
            q=sorted(x)[n-1-k]
            for L in range(-1,6): tot+=1; mal+=(sum(v>L for v in x)<=k)!=(q<=L)
g(que='percentil_basta',casos=tot,errores=mal)
# 3: H, D, un cambio en t; horizonte n. mensaje en 0. huecos<=H (también hasta el final) y el cambio avisado en [t,t+D]
def inst(t,H,n):
    k=1; u=0
    for m in (t,None):
        fin=t if m is not None else n
        while u+H<fin or (m is None and u+H<=n and False): u+=H; k+=1
        if m is not None: u=t; k+=1
    return k
def mejor(t,D,H,n):
    for r in range(0,n+1):
        for S in itertools.combinations(range(1,n+1),r):
            s=(0,)+S
            if all(b-a<=H for a,b in zip(s,s[1:]+(n,))) and any(t<=x<=t+D for x in S): return r+1,s
ej=[(H,D,t,n,inst(t,H,n),*mejor(t,D,H,n)) for H in (3,4) for D in (0,1) for n in range(4,11) for t in range(1,n-D+1)]
peor=[e for e in ej if e[1]==1 and e[5]<e[4]]
g(que='mensajes',casos=len(ej),sin_retraso_desacuerdos=sum(e[1]==0 and e[5]!=e[4] for e in ej),con_retraso_1_mejoran=len(peor),de=sum(e[1]==1 for e in ej),ejemplo_H_D_t_fin_instante_minimo_plan=peor[0] if peor else None)
# 1 y 2: funciones copiadas leyendo solo las definiciones del original
src=open('../sensores_bateria/prueba.py').read().split("tipos=[")[0].replace("out=open('resultados.jsonl','w')","")
exec(src); t0=time.time()
tab=[int(v) for v in open('../sensores_bateria/tabla.c').read().split('={')[1].split('}')[0].split(',')]
def adap(D):
    def p(x):
        c=max(0,math.ceil(x*100)); s=(0 if c>=800 else tab[(c+24)//25])+D
        return max(1,s//H)
    return p
def esc(paso,D):
    def p(x):
        q=max(0.,math.ceil(x/paso-1e-12)*paso); return salto(min(q,8.),D)
    return p
ex=[senal(t,s) for t in ('tranquila','puerta','justa','averia') for s in range(10,15)]
for D in (10,60,300):
    R={}; T={}
    for nom,p in (('regla',lambda x:salto(x,D)),('adaptador_C',adap(D)),('escalon_0.5',esc(.5,D)),('escalon_1',esc(1.,D)),('escalon_2',esc(2.,D))):
        n=a=b=0
        for f in ex:
            s=recorre(f,p); n+=len(s); u,v=tarde(f,s,D); a+=u; b+=v
        R[nom]=n; T[nom]=f'{a}/{b}'
    sal.write(json.dumps(dict(que='escalones',D=D,lecturas=R,tardias=T,ventaja_regla={k:round(1-R['regla']/v,4) for k,v in R.items()}))+'\n'); sal.flush(); print(D,R,T,flush=True)
print('s',round(time.time()-t0,1))
