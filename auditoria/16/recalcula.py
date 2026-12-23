"""Recalcula, desde los archivos recuperados, filas que la matriz daba por no comprobables.
Uso: python -I -B recalcula.py ZIP_TRASPASO VOTOS_NPZ CARPETA_SALIDA   (solo lee; escribe recalculo.json)
ZIP_TRASPASO = Descargas/CAMBRA_CODIGO_E_INFORMES_PARA_CLAUDE_2026-12-23.zip. Fila = posicion en el JSON, desde 0."""
import sys,io,csv,json,zipfile,re,hashlib,collections
import numpy as np,pandas as pd
from scipy.sparse import csr_matrix
from sklearn.metrics import accuracy_score  # comprueba que el entorno es el previsto
Z=zipfile.ZipFile(sys.argv[1]);B='CAMBRA_Traspaso_Claude_2026-12-23/';NL=set(Z.namelist())
M=list(csv.DictReader(io.StringIO(Z.read(B+'02_FUENTES/MAPA_ARCHIVOS.csv').decode())))
S={m['sha256']:B+m['stored_path'] for m in M if m['status']=='incluido' and B+m['stored_path'] in NL}
def lee(fin,cont=''):
    h={m['sha256'] for m in M if m['logical_path'].endswith(fin) and cont in m['logical_path'] and m['sha256'] in S}
    assert len(h)==1,(fin,len(h));h=h.pop();b=Z.read(S[h]);assert hashlib.sha256(b).hexdigest()==h;return b
T=lambda *a:pd.read_csv(io.BytesIO(lee(*a)))
L66='Interacciones_LXVI.zip!'
def T66(n):
    h=[x for x in NL if x.startswith(B+'03_ARCHIVO_RECUPERADO/Interacciones_LXVI.zip/') and x.endswith('_'+n)];assert len(h)==1;return pd.read_csv(io.BytesIO(Z.read(h[0])))
out={}
def fila(i,**k):
    d={q:[a if isinstance(a,(int,str)) else float(a),b if isinstance(b,(int,str)) else float(b)] for q,(a,b) in k.items()}
    ok=all(a==b if isinstance(a,(int,str)) else abs(a-b)<=.5001*10**-len(repr(a).split('.')[1]) for a,b in d.values())
    out[i]=dict(coincide=ok,cifras=d);print(i,'OK ' if ok else 'DIFIERE',d)
n=int
# LXV y LXVI
v=T66('variant_predictions.csv').iloc[400:];ac=lambda d,c:n((d[c]==d.gold).sum())
fila(72,**{c:(e,ac(v,c)) for c,e in dict(full_normalized=839,short_normalized=1389,zero_normalized=1173,full_sum=861,short_sum=1404,zero_sum=1381).items()})
p=T66('probe_predictions.csv').iloc[400:];b=p.full_vector==p.gold;z=p.zero_vector==p.gold
fila(73,sin=(1535,n(z.sum())),largo=(1504,n(b.sum())),corto=(1498,ac(p,'short_vector')),pierde=(23,n((b&~z).sum())),gana=(54,n((z&~b).sum())))
r=T66('repeat.csv');r=r[r.multiplier==1];fila(75,ahorro=(69.20,100*r.saving.mean()),perdidas=(7.5,r.lost.mean()),maximo=(25,n(r.lost.max())),pasan=(1,n(r['pass'].sum())),repartos=(20,len(r)))
e=T66('extend.csv');e=e[e.alpha==.001];g=e.groupby('model');q=e[e.model=='ridge']
fila(80,ridge=(51.69,100*q.saving.mean()),minimo=(1.48,100*q.saving.min()),maximo=(72.91,100*q.saving.max()),perd=(.60,q.lost.mean()),pasan=(11,n(q.success.sum())),directo=(49.60,100*g.saving.mean()['direct']),directo_p=(4,n(g.success.sum()['direct'])),acuerdo=(54.32,100*g.saving.mean()['agree']),acuerdo_p=(10,n(g.success.sum()['agree'])),media=(53.77,100*g.saving.mean()['mean']),media_p=(9,n(g.success.sum()['mean'])),acierta=(658.87,q.correct.mean()),base=(652.07,q.base.mean()))
s=T66('splits.csv');w=s[(s.seed==6602)&(s.model=='ridge')&(s.rule=='residual')];fila(81,ahorro=(8.16,100*w.saving.mean()),pasan=(0,n(w.success.sum())),repartos=(30,len(w)))
fila(82,ahorro=(45.09,100*q.cached.mean()),pasan=(9,n(((q.cached>.5)&(q.lost==0)).sum())))
d=T66('docs.csv');d=d[d.policy=='domain'].groupby('alpha')[['saving','missing']].mean();fila(83,a001=(20.03,100*d.saving[.001]),om=(2.27,d.missing[.001]),a005=(45.84,100*d.saving[.005]),a01=(53.08,100*d.saving[.01]))
a=T66('qa.csv');a=a[(a.variant=='mix')&(a.metric=='relative')];h=a[a.alpha==.05];fila(84,ahorro=(48.72,100*h.saving.mean()),acierta=(15.2,h.correct.mean()),base=(10.77,h.base.mean()),perd=(1.07,h.lost.mean()),pasan=(0,n(h['pass'].sum())),nada=(0,n(a[a.alpha==.001].reduced.sum())))
c=T66('routes.csv');au=(c.p_hot>=.5).astype(int);t=np.where(au==1,c.hot,c.wiki);o=np.where(au==1,c.hot_ok,c.wiki_ok);cf=(c.p_hot>=.9)|(c.p_hot<=.1)
fila(77,evidencia=(3188,n(o.sum())),tokens=(1805539,n(t.sum())),origen=(97.85,100*(au==c.domain).mean()),guarda=(3191,n(np.where(cf,o,1).sum())),guarda_ah=(44.02,100*(1-np.where(cf,t,c.full).sum()/c.full.sum())))
# LI, L, LII, LIII, XLV
l=T('LI_results.csv');l=l[(l.n==2)&(l.method=='cert')];fila(113,paradas=(429,n(l.stop.sum())),fallos=(227,n(l.failure.sum())))
k=T('LI_summary.csv');k=k[(k.n==25)&(k.method=='cert')].iloc[0];fila(112,paradas=(5,n(k.stop)),peores=(3,n(k.failure)),oraculo=(33,n(k.oracle)),horas=(-30.0,k.hours))
g=T('L/greedy.csv');q=g[g.m==41].groupby('ch').tv.mean();m=g.groupby('m')['match'].first();fila(111,c0=(.75145,q[0]),c1=(.59898,q[1]),iguala=(11,n(m.sum())),presupuestos=(12,len(m)))
r=T('LII/core/result.csv');r=r[r.tol==.05].set_index(['method','dataset']);f=lambda a,b,c='saved_charging_cal':100*r.loc[(a,b),c]
y=T('LII/core/recycle_summary.csv');y=y[y.method=='recycle'];ag=lambda t:(lambda q:100*(1-(q['mean']*q.n).sum()/1024/q.n.sum()))(y[y.tol==t])
fila(116,sin_c=(33.91,f('fused','CIFAR')),sin_f=(-15.92,f('fused','Fashion')),borr_c=(18.38,f('guard','CIFAR')),borr_f=(-23.67,f('guard','Fashion')),conf_c=(39.41,f('conformal','CIFAR')),conf_f=(-.11,f('conformal','Fashion')),inc_c=(1,n(f('conformal','CIFAR','wrong')/100)),inc_f=(0,n(f('conformal','Fashion','wrong')/100)),reg_c=(368,n(r.loc[('proxy','CIFAR'),'wrong'])),reg_f=(402,n(r.loc[('proxy','Fashion'),'wrong'])),u025=(43.62,ag(.025)))
w=y[y.tol==.05].set_index('dataset');fila(115,total=(54.14,ag(.05)),cifar=(40.64,100*w.reduction['CIFAR']),fashion=(8.34,100*w.reduction['Fashion']),svhn=(76.40,100*w.reduction['SVHN']),peor=(.03437,w.worst.max()),incumple=(0,n(w.bad.sum())))
q=T('LII/core/peak_summary.csv');q=q[q.dataset.isin(['CIFAR','Fashion','SVHN'])];fila(117,omite=(284,n(q.miss.sum())),falsas=(461,n(q.false.sum())),con_control=(0,n((q.new_miss+q.new_false).sum())),directas=(17377018,n(round((q.n*q.more).sum()))),mas1024=(14319,n(q.over.sum())),maximo=(1952,n(q.maximum.max())),ahorro=(16.46,100*(1-(q.n*q.total).sum()/1024/q.n.sum())))
u=T('LII/glasgow/summary.csv');u=u[(u.split=='main')&u.design.isin([f'LI{i:02d}' for i in range(1,13)])];j=u.groupby('method')[['stops','failures']].sum();x=u[u.method=='band'].sort_values('net_s').iloc[-1]
fila(119,paradas=(130,n(j.stops['band'])),fallos=(56,n(j.failures['band'])),mejor=(12,n(x.stops)),segundos=(37760,n(x.net_s)),pct=(9.97,x.net_pct),aud_p=(80,n(j.stops['band32'])),aud_f=(32,n(j.failures['band32'])))
q=T('LIII_Benchmarks/gas.csv');fila(227,potencia=(11.27,q.power.mean()),natural=(14.13,q.natural.mean()),azar=(35.11,q.random.mean()),registros=(13465,len(q)),lotes=(9,q.batch.nunique()))
q=T('Motor/real45.csv');q=q.groupby(['f','price']).q.agg(['min','max']);assert (q['min']==q['max']).all();q=q['min'];fila(219,**{f'f{a}_{b:g}':(e,n(q[a,b])) for a,b,e in [(0,.01,30948),(0,10,16414),(0,1e4,16244),(2,.01,43774),(2,10,29240),(2,1e4,29070)]})
q=T('Public/or.csv').sum();fila(218,selector=(9994,n(q.online)),fijo16=(9975,n(q.inf16)),xliv=(12890,n(q.prefix)),bloques=(325,len(T('Public/or.csv'))))
q=pd.read_csv(io.BytesIO(lee('Interacciones_LIX.zip!transfer.csv')));out['332_cifras']={f'{a} bits {b}':[round(100*x.accuracy,2),round(x.loss,4)] for (a,b),x in q.groupby(['bits','method'])[['accuracy','loss']].mean().iterrows()};print(332,out['332_cifras'])
# Compra de votos: regla de LII/datos/frente.py escrita de nuevo y ejecutada con los votos originales
z=np.load(sys.argv[2]);X,Y=(z[k][np.argsort(z['A'],kind='stable')].reshape(2571,200) for k in 'IL');NB,NI=2571,10000
G=csr_matrix((np.ones(X.size),(np.arange(NB).repeat(200),X.ravel())),shape=(NB,NI));tot=np.bincount(X.ravel(),minlength=NI);fin=np.zeros((NI,10),int);np.add.at(fin,(X.ravel(),Y.ravel()),1)
def compra(p,tam,sem):
    g=np.random.default_rng(sem);rem=tot.copy();C=np.zeros((NI,10),int);ab=np.ones(NI,bool);ya=np.zeros(NB,bool);k=0
    while ab.any():
        me=G@ab.astype(float);e=np.flatnonzero((me>0)&~ya);dd=g.random(NB);t=e[np.argsort(-me[e]-dd[e])[:tam if k else int(p*NB)]]
        ya[t]=True;u=X[t].ravel();np.add.at(rem,u,-1);np.add.at(C,(u,Y[t].ravel()),1);v=np.sort(C*16-np.arange(10),1);ab=v[:,-1]-v[:,-2]<=16*rem;k+=1
    assert (C.argmax(1)==fin.argmax(1)).all();return n(NB-ya.sum()),k
F=T('LII/datos/front.csv');R=[(q.pilot,n(q.block),n(q.seed),*compra(q.pilot,n(q.block),n(q.seed)),2571-n(q.batches),n(q.rounds)) for q in F.itertuples()]
D=pd.DataFrame(R,columns='inicial bloque semilla evita rondas evita_arch rondas_arch'.split());me=D.groupby(['inicial','bloque'])[['evita','rondas']].mean()
fila(261,ejecuciones_iguales=(100,n(((D.evita==D.evita_arch)&(D.rondas==D.rondas_arch)).sum())),media=(157.0,me.evita[.75,128]),peor=(145,n(D[(D.inicial==.75)&(D.bloque==128)].evita.min())))
fila(262,una_semilla=(203,n(D[(D.inicial==.75)&(D.bloque==64)&(D.semilla==56)].evita.iloc[0])))
out['262_detalle']=dict(misma_regla_5_semillas=D[(D.inicial==.75)&(D.bloque==64)].evita.tolist(),media=me.evita[.75,64],rondas=me.rondas[.75,64],ejecuciones_que_dan_203=n((D.evita==203).sum()),por_configuracion={f'{a}/{b}':[x.evita,x.rondas] for (a,b),x in me.iterrows()});print(out['262_detalle'])
c=collections.defaultdict(set);cp=collections.defaultdict(set)
for m in M:
    for v in re.findall(r'Interacciones_([IVXL]+)(?:_[A-Za-z_]+)?\.zip!',m['logical_path'])[-1:]:
        c[v].add(m['sha256'] or m['logical_path']);cp[v]|={m['sha256']} if m['sha256'] in S else set()
out['archivos_por_version']={v:[len(cp[v]),len(c[v])] for v in c}
json.dump(out,open(sys.argv[3]+'/recalculo.json','w'),ensure_ascii=False,indent=1)
