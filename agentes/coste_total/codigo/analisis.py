"""Coste total de los selectores con límite de calidad. Solo datos ya medidos + CPU cronometrada en este Mac."""
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comun import *
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
SEED=20261223;B=10000
rows=load();by={s['id']:s for s in rows};orden=[s['id'] for s in rows]
cpu=json.load(open(RES+'cpu_selector.json'))['resumen']
PRI=cpu['LXII_archivado_media_ms']/1000;SE=PRI+cpu['E']['media_ms']/1000;BM=cpu['bm25']['media_ms']/1000
def tsel(m): return 0. if m in('full','recorte') else BM if m.startswith('bm25') else PRI if m=='prior' else SE
# A_bm25/B_bm25 reciben el presupuesto de otra política, así que su coste real de CPU no es el de BM25 solo: se cobra completo.
pi,po,pc=2e-6,8e-6,1/3600
pol={m:policy(m) for m in 'full E B prior bm25_docs A_bm25 B_bm25 A_tfidf A C I F L K'.split()}
out={'supuestos':dict(entrada=pi,salida=po,cpu_hora=1,cpu_prior_s=PRI,cpu_E_s=SE,cpu_bm25_s=BM,semilla=SEED,remuestreos=B)}
def arr(m,ids):
    d=pol[m];return {k:np.array([d[i][k] for i in ids],float) for k in('input','output')}|dict(ok=np.array([contains(d[i]['answer'],by[i]['gold']) for i in ids],float),em=np.array([exact(d[i]['answer'],by[i]['gold']) for i in ids],float))
def boot(n,f):
    g=np.random.default_rng(SEED);v=[]
    for a in range(0,B,250): v.append(f(g.integers(0,n,(min(250,B-a),n))))
    v=np.concatenate(v);return [float(x) for x in np.percentile(v,[2.5,97.5])]
def cost(a,m,pi=pi,po=po,pc=pc): return a['input']*pi+a['output']*po+tsel(m)*pc
def comp(m,ref,ids,pi=pi,po=po,pc=pc):
    x,y=arr(m,ids),arr(ref,ids);cx,cy=cost(x,m,pi,po,pc),cost(y,ref,pi,po,pc);n=len(ids);d=x['ok']-y['ok']
    perd,gan=int((d<0).sum()),int((d>0).sum());de=x['em']-y['em']
    r=dict(politica=m,rival=ref,n=n,ent=float(x['input'].mean()),ent_rival=float(y['input'].mean()),sal=float(x['output'].mean()),sal_rival=float(y['output'].mean()),
      ahorro_entrada=float(1-x['input'].sum()/y['input'].sum()),coste_1000=float(cx.mean()*1000),coste_rival_1000=float(cy.mean()*1000),
      ahorro_total=float(1-cx.sum()/cy.sum()),ahorro_ic=boot(n,lambda I:1-cx[I].sum(1)/cy[I].sum(1)),
      aciertos=int(x['ok'].sum()),aciertos_rival=int(y['ok'].sum()),dif_pp=float(d.mean()*100),dif_ic=[100*v for v in boot(n,lambda I:d[I].mean(1))],
      ganados=gan,perdidos=perd,p=mcnemar(gan,perd),perdidos_pct=100*perd/n,exactos=[int(x['em'].sum()),int(y['em'].sum()),int((de>0).sum()),int((de<0).sum())],
      coste_por_acierto=float(cx.sum()/max(1,x['ok'].sum())),coste_por_acierto_rival=float(cy.sum()/max(1,y['ok'].sum())))
    r['limite_neto']=r['dif_ic'][0]>=-1;r['limite_estricto']=r['perdidos_pct']<=1;return r
I350=orden[:350];IB=[i for i in orden if i in pol['B']]
out['contra_completo']=[comp('E','full',orden),comp('B','full',IB)]+[comp(m,'full',I350) for m in pol if m!='full']
out['E_contra_rivales']=[comp('E',m,I350) for m in('prior','bm25_docs','A_bm25','B_bm25','A_tfidf','C','I')]
out['prior_contra_bm25_docs']=comp('prior','bm25_docs',I350)
F,Ex=arr('full',orden),arr('E',orden);n=len(orden);loss=(F['ok']>Ex['ok'])
c0,cE=cost(F,'full'),cost(Ex,'E')
evE=np.array([cov(by[i],by[i]['plans']['E']) for i in orden])
out['perdidas_E']=dict(total=int(loss.sum()),con_evidencia_completa=int((loss&evE).sum()),sin_evidencia=int((loss&~evE).sum()),preguntas_sin_evidencia=int((~evE).sum()))
# --- caché: fracción f de la entrada original leída de caché; el texto reducido no reutiliza nada
def fstar(I=None,r=.1,pi=pi,po=po):
    a,b=(F['input'],F['output']);q=lambda v:v.sum() if I is None else v[I].sum(1)
    full=q(a)*pi+q(b)*po;e=q(Ex['input'])*pi+q(Ex['output'])*po+tsel('E')*pc*n
    return (full-e)/(q(a)*pi*(1-r))
out['cache_f']=[dict(lectura=r,f=float(fstar(r=r)),ic=boot(n,lambda I:fstar(I,r))) for r in(.025,.05,.1,.25,.5)]
out['cache_f_por_precio']=[dict(entrada=p,razon_salida=k,f_con_lectura_0_1=float(fstar(r=.1,pi=p*1e-6,po=p*k*1e-6))) for p in(.02,.1,.5,2,4,10) for k in(1,5,8)]
# preguntas sobre el mismo contexto a partir de las que gana la caché
def nstar(w,r,I=None,ent=None):
    q=lambda v:v.mean() if I is None else v[I].mean(1)
    L=q(F['input']);dif=q(Ex['input'])*pi+(q(Ex['output'])-q(F['output']))*po+tsel('E')*pc-L*r*pi
    x=(w-r)*L*pi/dif
    return np.where(dif>0,x,1e9)   # 1e9 = la caché no gana nunca
out['cache_N']=[dict(escritura=w,lectura=r,N=float(nstar(w,r)),ic=boot(n,lambda I:nstar(w,r,I))) for w,r in((1.25,.025),(1.25,.05),(1.25,.1),(1,.1),(1,.25),(1,.5))]
# coste relativo del selector frente a caché con N preguntas por contexto
out['cache_curva']=[dict(N=N,ahorro=float(1-cE.sum()/(F['input'].sum()*pi*min(1,(1.25+(N-1)*.1)/N)+F['output'].sum()*po))) for N in(1,2,3,4,5,10,20,50)]
# mismo cálculo para los rivales sencillos, 350 preguntas, escritura 1,25 y lectura 0,1
out['cache_N_rivales']=[]
for m in('E','prior','bm25_docs','I'):
    x,y=arr(m,I350),arr('full',I350);D=(cost(x,m)-y['output']*po-y['input']*.1*pi);G=1.15*y['input']*pi
    out['cache_N_rivales'].append(dict(politica=m,N=float(G.mean()/D.mean()),ic=boot(350,lambda I:G[I].mean(1)/D[I].mean(1))))
# coste de cada acierto adicional frente a BM25 por documentos
out['coste_acierto_extra']=[]
for m in('E','prior','I','C'):
    x,y=arr(m,I350),arr('bm25_docs',I350);dc=cost(x,m)-cost(y,'bm25_docs');dk=x['ok']-y['ok']
    out['coste_acierto_extra'].append(dict(politica=m,usd_por_acierto_extra=float(dc.mean()/dk.mean()),aciertos_extra_pp=float(100*dk.mean()),ic=boot(350,lambda I:np.where(dk[I].mean(1)>0,dc[I].mean(1)/np.maximum(dk[I].mean(1),1e-12),1e9))))
# control de la métrica: la contención por letras acepta «no» dentro de «not»; aquí se exigen palabras enteras y se quitan sí/no
def palabras(v,g):
    a,b=norm(v).split(),norm(g).split();return int(any(a[i:i+len(b)]==b for i in range(len(a)-len(b)+1))) if b else 0
out['metrica_control']=[]
for m,ref,ids in(('E','full',orden),('E','prior',I350),('E','bm25_docs',I350),('bm25_docs','full',I350),('prior','full',I350)):
    for et,J in(('palabras enteras',ids),('palabras enteras, sin sí/no',[i for i in ids if norm(by[i]['gold']) not in('yes','no')])):
        x=np.array([palabras(pol[m][i]['answer'],by[i]['gold']) for i in J]);y=np.array([palabras(pol[ref][i]['answer'],by[i]['gold']) for i in J]);d=(x-y).astype(float);g_,l_=int((d>0).sum()),int((d<0).sum())
        out['metrica_control'].append(dict(politica=m,rival=ref,metrica=et,n=len(J),aciertos=int(x.sum()),aciertos_rival=int(y.sum()),ganados=g_,perdidos=l_,perdidos_pct=100*l_/len(J),dif_pp=100*float(d.mean()),dif_ic=[100*v for v in boot(len(J),lambda I:d[I].mean(1))],p=mcnemar(g_,l_)))
# --- precios
out['precios']=[]
for p in(.02,.05,.1,.5,1,2,4,10):
    for k in(1,4,5,8):
        P,Q=p*1e-6,p*k*1e-6;a,e=cost(F,'full',P,Q),cost(Ex,'E',P,Q)
        out['precios'].append(dict(entrada=p,razon=k,ahorro=float(1-e.sum()/a.sum()),ic=boot(n,lambda I:1-e[I].sum(1)/a[I].sum(1)),usd_por_1000=float((a-e).mean()*1000)))
def pmin(k,s): # precio mínimo de entrada (USD/M) para ahorro s
    num=tsel('E')*pc;den=(1-s)*(F['input'].mean()+k*F['output'].mean())-(Ex['input'].mean()+k*Ex['output'].mean());return float(num/den*1e6) if den>0 else None
out['precio_minimo']=[dict(razon=k,equilibrio=pmin(k,0),para_20=pmin(k,.2)) for k in(1,4,5,8)]
# --- tamaño medido, por cuartiles
q=np.quantile(F['input'],[0,.25,.5,.75,1]);out['tamano']=[]
for a in range(4):
    M=np.where((F['input']>=q[a])&((F['input']<q[a+1]) if a<3 else True))[0];x,y=cE[M],c0[M];d=(Ex['ok']-F['ok'])[M]
    out['tamano'].append(dict(desde=float(q[a]),hasta=float(q[a+1]),n=len(M),ent=float(F['input'][M].mean()),ahorro=float(1-x.sum()/y.sum()),ic=boot(len(M),lambda I:1-x[I].sum(1)/y[I].sum(1)),dif_pp=float(100*d.mean()),dif_ic=[100*v for v in boot(len(M),lambda I:d[I].mean(1))],perdidos=int((d<0).sum()),perdidos_pct=float(100*(d<0).mean()),usd_1000=float((y-x).mean()*1000)))
out['por_banco']=[comp('E','full',[i for i in orden if by[i]['domain']==d]) for d in('wiki','hot')]
# --- extrapolación de tamaño y longitud de salida (SUPUESTO: mismo porcentaje de recorte, CPU proporcional)
s=1-Ex['input'].sum()/F['input'].sum();L0=F['input'].mean();o0,o1=F['output'].mean(),Ex['output'].mean()
out['extrapolacion']=[]
for L in(1000,4000,16000,64000,128000):
    for p,k in((.1,5),(2,5),(4,5)):
        P=p*1e-6
        for O in(23,300,1000):
            a=L*P+O*P*k;e=L*(1-s)*P+O*o1/o0*P*k+tsel('E')*pc*L/L0
            out['extrapolacion'].append(dict(L=L,entrada=p,salida_tokens=O,ahorro=1-e/a,usd_1000=(a-e)*1000))
def omax(L,k,t=.2): # salida máxima para conservar ahorro t con razón k, a 2 USD/M
    P=2e-6;g=o1/o0;num=L*P*(1-t)-L*(1-s)*P-tsel('E')*pc*L/L0;return num/(k*P*(g-1+t))
out['salida_maxima_para_20']=[dict(L=L,razon=k,tokens=float(omax(L,k))) for L in(1187,4000,16000,64000) for k in(4,5,8)]
# --- reintentos
def retry(m,mask,ids=orden):
    x,y=arr(m,ids),arr('full',ids);cx,cy=cost(x,m),cost(y,'full');tot=cx+mask*cy;ok=np.where(mask,y['ok'],x['ok']);d=ok-y['ok'];nn=len(ids)
    return dict(politica=m,n=nn,reintentos_pct=float(100*mask.mean()),ahorro=float(1-tot.sum()/cy.sum()),ic=boot(nn,lambda I:1-tot[I].sum(1)/cy[I].sum(1)),aciertos=int(ok.sum()),aciertos_sin=int(x['ok'].sum()),aciertos_completo=int(y['ok'].sum()),perdidos=int((d<0).sum()),perdidos_sin=int((x['ok']<y['ok']).sum()),ganados=int((d>0).sum()))
NO=re.compile(r'\b(not (provided|mentioned|specified|given|stated|enough|contain|include|possible|clear|available)|(does|do|is|are|did) not (provide|mention|specify|contain|include|state)|no (information|mention)|cannot|impossible|unknown|unable)\b',re.I)
w=lambda t:set(re.findall(r'[a-z0-9]+',t.lower()))
def avisos(m,ids):
    d=pol[m];c=np.array([d[i]['output']>=32 for i in ids]);no=np.array([bool(NO.search(d[i]['answer'])) for i in ids])
    fu=np.array([bool((w(d[i]['answer'])-set(ENGLISH_STOP_WORDS))-w(by[i]['question']+' '+render(by[i],m))) for i in ids])
    return dict(cortada=c,no_consta=no,palabra_ajena=fu)
out['reintentos']=[]
for m,ids in(('E',orden),('prior',I350),('bm25_docs',I350)):
    x,y=arr(m,ids),arr('full',ids);A=avisos(m,ids);A['ideal']=y['ok']>x['ok'];A['ideal_por_evidencia']=np.array([not cov(by[i],by[i]['plans'][m]) for i in ids])
    for k,v in A.items(): out['reintentos'].append(dict(aviso=k)|retry(m,v,ids))
out['reintento_maximo']=dict(equilibrio=float((c0-cE).mean()/c0.mean()),ic=boot(n,lambda I:1-cE[I].sum(1)/c0[I].sum(1)),para_20=float((c0-cE).mean()/c0.mean()-.2))
from tokenizers import Tokenizer
tk=Tokenizer.from_file(MODEL+'/tokenizer.json')
def recorte_plan(s):
    k=len(tk.encode(render(s,'E'),add_special_tokens=False).ids);c=render(s,'full');off=tk.encode(c,add_special_tokens=False).offsets;fin=off[min(k,len(off))-1][1]
    pos=0;pl=[]
    for j,t in enumerate(s['titles']):
        if not s['sentences'][j]: continue
        pos+=len(t)+1
        for l,x in enumerate(s['sentences'][j]):
            pos+=len(x)
            if pos<=fin+1: pl.append((j,l))
        pos+=1
    return pl
ev={m:sum(cov(s,s['plans'][m]) for s in rows) for m in('full','E','prior','bm25_docs','A_bm25','B_bm25','A','C','I')};ev['recorte_mismos_tokens_que_E']=sum(cov(s,recorte_plan(s)) for s in rows)
out['evidencia_completa_de_3205']=ev
# --- errores: valor que anula el ahorro
def vstar(I=None):
    q=lambda v:v.mean() if I is None else v[I].mean(1);return q(c0-cE)/q(loss.astype(float))
g=(c0-cE).mean();ev=(~evE).astype(float)
out['valor_error']=dict(ahorro_por_pregunta=float(g),perdidas_brutas_E=dict(tasa=float(loss.mean()),v=float(vstar()),ic=boot(n,vstar)),
   solo_evidencia_perdida=dict(tasa=float(ev.mean()),v=float(g/ev.mean()),ic=boot(n,lambda I:(c0-cE)[I].mean(1)/ev[I].mean(1))),
   por_precio=[dict(entrada=p,razon=5,v_bruta=float((cost(F,'full',p*1e-6,5e-6*p)-cost(Ex,'E',p*1e-6,5e-6*p)).mean()/loss.mean()),v_evidencia=float((cost(F,'full',p*1e-6,5e-6*p)-cost(Ex,'E',p*1e-6,5e-6*p)).mean()/ev.mean())) for p in(.1,.5,2,4,10)])
# --- coste fijo de poner el selector en marcha (supuesto)
out['amortizacion']=[dict(coste_fijo=f,entrada=p,preguntas=float(f/(cost(F,'full',p*1e-6,5e-6*p)-cost(Ex,'E',p*1e-6,5e-6*p)).mean())) for f in(500,5000) for p in(.1,2,4,10)]
# --- filas LXII, LXIII, LXV, LXVI, LXVII a partir de agregados publicados (sin datos por pregunta en el disco)
a,b_=.317324,.160264;L=155310*2e-6
out['historicas']=dict(LXII_ahorro=1-b_/a,LXII_f=(a-b_)/(L*.9),LXII_cpu_total_ahorro=1-574.81/1000.47,LXII_usd_por_1000=(a-b_)/150*1000,LXII_valor_error_5_de_150=(a-b_)/5,
   LXII_N_1_25_0_1=(1.25-.1)*L/(b_-(a-L)-.1*L),
   LXV_ahorro_entrada=1-1805539/3784266,LXV_f=.5208/.9,
   LXVI_ridge_reintento=(1-21/117)-.5169,LXVII_A30_reintento=4044/21000,LXVII_A50_reintento=8254/35000,
   LXVII_reintento_max_equilibrio=1-21/117,LXVII_reintento_max_20=1-21/117-.2,LXVII_reintento_max_60=1-21/117-.6,
   LXVII_usd_por_1000=117*.584684*2e-6*1000,LXVII_perdidas_por_1000=.58/700*1000,LXVII_valor_error=117*.584684*2e-6/(.58/700),
   LXIII_conservadora=1-222228/187200,
   LXII_LLMLingua2_cpu_s_por_pregunta=863.6/20,LXII_hibrido_cpu_s_por_pregunta=89.9/20)
# --- tarifas públicas consultadas el 23-12-2026 (platform.claude.com/docs, página de precios), por millón de tokens
out['tarifas_reales']=[]
for et,p,o,w_,r_ in(('0,10/0,50',.1,.5,1.25,.1),('2/10',2,10,1.25,.05),('4/20',4,20,1.25,.05),('8/40',8,40,1.25,.025)):
    P,Q=p*1e-6,o*1e-6;a,e=cost(F,'full',P,Q),cost(Ex,'E',P,Q);L_=F['input'].mean()*P;D=(e.mean()-F['output'].mean()*Q)-r_*L_
    out['tarifas_reales'].append(dict(tarifa=et,ahorro_sin_cache=float(1-e.sum()/a.sum()),usd_por_millon_preguntas=float((a-e).mean()*1e6),preguntas_por_contexto_para_empatar=float((w_-r_)*L_/D),f=float((a-e).mean()/(L_*(1-r_))),valor_error_bruto=float((a-e).mean()/loss.mean())))
out['prompts_menores_de_512']=int((F['input']<512).sum())
# --- recorte generado en CPU
C={m:lines(RES+f'cpu_{m}.jsonl') for m in('E','recorte','full')};ids=[i for i in orden if i in C['E'] and i in C['recorte']];i3=[i for i in ids if i in C['full']]
if len(ids)>=30:
    keep=pol;pol=C
    ok=lambda P,m,i:contains(P[m][i]['answer'],by[i]['gold'])
    ce=np.array([C['E'][i]['cpu']+SE for i in i3]);cf=np.array([C['full'][i]['cpu'] for i in i3])
    out['recorte']=dict(n=len(ids),E_vs_recorte=comp('E','recorte',ids))
    out['cpu_generacion']=dict(n=len(i3),cpu_s={m:float(np.mean([C[m][i]['cpu'] for i in i3])) for m in C},ahorro_cpu_E=float(1-ce.sum()/cf.sum()),ic=boot(len(i3),lambda I:1-ce[I].sum(1)/cf[I].sum(1)))
    out['estabilidad_entre_equipos']={m:dict(n=len(J),identicas=sum(C[m][i]['answer']==keep[m][i]['answer'] for i in J),pierde=sum(ok(keep,m,i)>ok(C,m,i) for i in J),gana=sum(ok(keep,m,i)<ok(C,m,i) for i in J),mismos_tokens=all(C[m][i]['input']==keep[m][i]['input'] for i in J)) for m,J in(('E',ids),('full',i3))}
    pol=keep
    # recorte con las respuestas de E de la campaña original no se usa: mezclaría equipos
json.dump(out,open(RES+'resultados.json','w'),indent=1,ensure_ascii=False)
R=lambda v:round(v,4) if isinstance(v,float) else [R(x) for x in v] if isinstance(v,list) else {k:R(x) for k,x in v.items()} if isinstance(v,dict) else v
for k,v in out.items():
    print('##',k)
    for x in (v if isinstance(v,list) else [v]): print('  ',json.dumps(R(x),ensure_ascii=False))
