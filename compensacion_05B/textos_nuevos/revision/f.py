import sys,json,numpy as np
sys.dont_write_bytecode=True
sys.path[:0]=['/private/tmp/claude-501/s/042050857586/scratchpad/verifica_nuevos','/private/tmp/claude-501/s/042050857586/scratchpad/codec']
A="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/textos_nuevos/"
J=json.load(open(A+'textos.json'));I=np.array([x['idioma'] for x in J]);P=np.array([x['parte'] for x in J]);ex=np.load(A+'ids_nuevos.npy').astype('i8');L=lambda b:np.load(A+b.replace('/','/sellado/')+'.npy');o=L('wiki/orig')
g=[{tuple(v[j:j+16]) for j in range(498)} for v in ex];par=list(range(270))
def raiz(i):
    while par[i]!=i:i=par[i]
    return i
for i in range(270):
    for j in range(i):
        if len(g[i]&g[j])>20:par[raiz(i)]=raiz(j)
C=np.array([raiz(i) for i in range(270)]);print('grupos de casi duplicados:',{p+l:(int(((P==p)&(I==l)).sum()),len(set(C[(P==p)&(I==l)]))) for p in('examen','noticias') for l in('en','es','zh')})
rng=np.random.default_rng(3);pc=lambda x:100*np.expm1(x)
def cl(d,p,mask):
    ms=[];bs=[]
    for l in('en','es','zh'):
        s=(P==p)&(I==l)&mask;v=d[s];c=C[s];u=np.unique(c);S=np.array([v[c==k].sum() for k in u]);N=np.array([(c==k).sum() for k in u]);r=rng.integers(0,len(u),(10000,len(u)));ms.append(v.mean());bs.append(S[r].sum(1)/N[r].sum(1))
    return pc(np.mean(ms)),pc(np.percentile(np.mean(bs,0),[2.5,97.5]))
todo=np.ones(270,bool);uni=C==np.arange(270);nb=np.exp(o)>6
for a,b in(('wiki/comps4','wiki/gptqf4'),('tres/comps4','tres/gptqf4'),('wiki/comps3','wiki/gptqf4'),('tres/comps3','tres/gptqf4'),('tres/comps4','tres/compn4'),('wiki/comps4','wiki/compn4')):
    for p in('examen','noticias'):
        d=L(a)-L(b);print(a,b,p,*['| %s %+.2f [%+.2f %+.2f]'%(n,m,*c) for n,(m,c) in(('por grupos',cl(d,p,todo)),('sin duplicados',cl(d,p,uni)),('sin PPL<6',cl(d,p,nb)))])
# rotacion sola: 8 matrices (capa 2 q v gate up down; capa 9 q v o), razones frente a gptqf con la misma calibracion, error medido con textos del examen
r={'wiki':dict(hs=[.677,.498,1.042,1.023,.517,.417,.553,.908],hg=[.525,.390,.797,.786,.400,.332,.438,.705],cs=[.322,.247,.511,.497,.249,.188,.243,.410],g32=[.595,.521,.652,.650,.664,.716,.624]),
 'tres':dict(hs=[2323/3123,2993/5417,3103/2948,7190/6914,4167/5976,1488/3351,3308/5475,3578/3887],hg=[1803/3123,2351/5417,2392/2948,5569/6914,3211/5976,1167/3351,2571/5475,2811/3887],cs=[1103/3123,1438/5417,1499/2948,3472/6914,2007/5976,655/3351,1442/5475,1620/3887],g32=[1935/3123,2860/5417,1955/2948,4585/6914,2297/3351,3971/5475,2438/3887])}
D={'wiki':(.1495,.0389),'tres':(.0703,.0203)}
for c in r:
    m={k:float(np.exp(np.mean(np.log(v)))) for k,v in r[c].items()};print(c,'media geom frente a gptqf',{k:round(v,3) for k,v in m.items()},'parte del log del error: Had+sim %.2f Had+gauss %.2f'%(np.log(m['hs'])/np.log(m['cs']),np.log(m['hg'])/np.log(m['cs'])))
    G,S=D[c];al=np.log(S/G)/np.log(m['cs'])
    for k in('hs','hg','g32'):
        e1=G*m[k]**al;e2=S*(m[k]/m['cs'])**1.05;print('   ',k,'PPL frente a gptqf estimada: interpolando %.1f %% ; desde comps con exponente 1,05: %.1f %% ; total medido %.1f %%'%(pc(e1-G),pc(e2-G),pc(S-G)))
# bytes
V=272412416
for n,b in(('orig',715653120),('gptq_of',186885120),('awq_of',185902080),('gptqf4',187231744),('gptqf4 cero 4 bits',184504320+(2795520-68096)//2),('comps4',184504320),('comps3',139776000),('exl3 4',180013728),('exl3 3',135285408)):print('%-20s internos %.1f MB total %.1f MB  bits/peso %.2f  vs gptqf4: internos %+.1f %% total %+.1f %%'%(n,b/1e6,(b+V)/1e6,8*(b+V)/494032768,100*(b/187231744-1),100*((b+V)/(187231744+V)-1)))
# descodificacion de los oficiales
import weights,q as Q
K='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/capt/';st=weights.ST(weights.BASE);g4=weights.ST(weights.GPTQ);aw=weights.ST(weights.AWQ)
for i,m in((12,'self_attn.q_proj'),(0,'self_attn.o_proj'),(6,'mlp.up_proj')):
    n=f'model.layers.{i}.{m}';W=st.get(n+'.weight').astype('f');H=np.load(f'{K}{i}_{m}_res.npy');Y=weights.gptq_weight(g4,n).astype('f');Z=weights.awq_weight(aw,n).astype('f')
    c=[float(np.corrcoef(W.ravel(),X.ravel())[0,1]) for X in(Y,Z)];print(n,'gptq oficial: error rel %.4f ponderado %.6f corr %.5f | awq corr (sin deshacer su reescalado) %.5f'%(np.square(W-Y).sum()/np.square(W).sum(),Q.err(W,Y,H),c[0],c[1]))
