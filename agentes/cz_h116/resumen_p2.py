import json,glob,sys,numpy as np
F=[r for f in sorted(glob.glob(sys.argv[1]+'/9123*_*.json')) for r in json.load(open(f))]; assert len(F)==400
r=np.random.default_rng(1); S={}
A=lambda k,j=0:np.array([x[k][j] for x in F],float)
S['totales']={k:[int(A(k,j).sum()) for j in range(4)] for k in ('a','b','b2','c','d','exacta')}
def ah(x,y):
    I=r.integers(0,400,(5000,400)); v=1-y[I].sum(1)/x[I].sum(1); return [round(100*float(z),2) for z in (1-y.sum()/x.sum(),*np.quantile(v,[.025,.975]))]
for n,(x,y) in dict(c_sobre_a=('a','c'),c_sobre_b=('b','c'),c_sobre_b2=('b2','c'),d_sobre_c=('c','d'),exacta_sobre_c=('c','exacta')).items():
    S[n]={m:ah(A(x,j),A(y,j)) for j,m in enumerate(('consultas','entrada','salida'))}
d=A('c')-A('d'); b=d[r.integers(0,400,(5000,400))].mean(1); S['c_menos_d_por_mundo']=[round(float(z),2) for z in (d.mean(),*np.quantile(b,[.025,.975]))]; S['d_menos_igual_mas']=[int((d>0).sum()),int((d==0).sum()),int((d<0).sum())]
S['por_estados_consultas_medias']={m:{k:round(float(np.mean([x[k][0] for x in F if x['m']==m])),1) for k in ('a','c','d','exacta')} for m in sorted({x['m'] for x in F})}
S['familias']={f:{k:sum(x[k][0] for x in F if x['f']==f) for k in ('a','b','c','d','exacta')} for f in ('single','double','wide','alias','delayed')}
print(json.dumps(S,indent=0)); json.dump(S,open(sys.argv[2],'w'),indent=0)
