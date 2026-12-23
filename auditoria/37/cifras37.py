"""Auditoria 37: recalcula cifras de AUDITORIA_WEIGHTLAB.md desde los datos guardados, con codigo y semilla propios. Compara con lo escrito (valor, tolerancia)."""
import os,json,numpy as np
from math import comb
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(R); rng=np.random.default_rng(3701); pc=lambda x:100*np.expm1(x); F=[]
def ck(sec,que,v,esc,tol): F.append((sec,que,float(v),esc,abs(v-esc)<=tol)); 
def ic(d,gr=None,B=20000):
    if gr is not None: u,g=np.unique(gr,return_inverse=True); s=np.bincount(g,d); c=np.bincount(g); r=rng.integers(0,len(u),(B,len(u))); b=s[r].sum(1)/c[r].sum(1)
    else: b=d[rng.integers(0,len(d),(B,len(d)))].mean(1)
    return pc(d.mean()),*pc(np.quantile(b,[.025,.975]))
def tres(sec,que,d,esc,tol=.006,tolic=.06,gr=None):
    for n,v,e,t in zip(('','ic-','ic+'),ic(d,gr),esc,(tol,tolic,tolic)): ck(sec,que+' '+n,v,e,t)
def media(ds):   # cada idioma pesa igual
    b=np.mean([d[rng.integers(0,len(d),(20000,len(d)))].mean(1) for d in ds],0); return pc(np.mean([d.mean() for d in ds])),*pc(np.quantile(b,[.025,.975]))
J=lambda f:json.load(open(f))
# 54 (temperatura 1: la columna raw_; con la calibrada sale +273,2)
t={k:np.array(J(f'campana_4bits/test/{k}/result.json')['raw_window_nll']) for k in('bf16','b2.5-m15','b4-m31','b4.25-m31')}
tres('54','2,5 frente a 4 bits',t['b2.5-m15']-t['b4-m31'],(276.69,267.7,285.9),.01,.6)
for k,p in(('bf16',22.72),('b4.25-m31',25.44),('b4-m31',26.70),('b2.5-m15',100.59)): ck('54','PPL '+k,np.exp(t[k].mean()),p,.006)
# 56
x=[json.loads(l) for l in open('intercambios_05B/resultados.jsonl')]; e=[r for r in x if r['tipo']=='examen'][-1]; k=[a for a in e if isinstance(e[a],dict) and all(isinstance(z,list) and len(z)==128 for z in e[a].values())]
if k: n=e[k[0]]; n={a:np.array(b) for a,b in n.items()}; tres('56','sencillo/partida',n['sencillo']-n['partida'],(-10.2,-11.2,-9.2),.06,.1); tres('56','conjunto/sencillo',n['conjunto']-n['sencillo'],(-.2,-.5,.1),.06,.06); tres('56','bloques de 8',n['sencillo']-n['partida'],(-10.2,-11.4,-9.1),.06,.15,np.arange(128)//8); ck('56','ventanas mejor',(n['sencillo']<n['partida']).sum(),122,0)
else: print('56: perdidas del examen no guardadas',list(e))
# 51
g={r['name']:r for r in J('resultados_vocabulario_05B/grid_test.json')['results']}; b0=g['ref_bf16']['nll']
for a,v in(('trellis_6',.44),('trellis_5',1.02),('trellis_4',4.56),('trellis_3',14.63)):
    if a in g: ck('51',a,pc(g[a]['nll']-b0),v,.006)
g={r['name']:r for r in J('resultados_vocabulario_05B/prot_test.json')['results']}; print('51 prot:',{k:(round(float(pc(r['nll']-b0)),2),r.get('table_bytes')) for k,r in g.items()})
# 61
z=np.load('wl27_prueba/resultados_nuevos.npz'); L=np.array([a['idioma'] for a in J('wl27_prueba/nuevos.json')]); T=dict(en=((.41,.35,.47),(3.33,3.15,3.52),(.47,.39,.55)),es=((.76,.65,.86),(1.87,1.68,2.06),(.42,.33,.51)),zh=((.85,.52,1.19),(2.64,1.94,3.30),(.49,.25,.71)),ko=((1.21,.84,1.62),(1.61,1.24,2.0),(.02,-.19,.22)),ar=((1.52,1.15,1.88),(2.49,2.0,3.0),(.74,.56,.93)),hi=((.27,.08,.46),(.44,.19,.69),(-.05,-.15,.04)))
P={k:z['nll_'+k].astype('d').mean(1) for k in('fp16','wl27','int4','q5k')}
for l,v in T.items():
    for a,w in zip(('wl27','int4','q5k'),v): tres('61',f'{l} {a}',(P[a]-P['fp16'])[L==l],w)
tres('61','en wl27/q5k',(P['wl27']-P['q5k'])[L=='en'],(-.07,-.17,.04)); o=z['ok_fp16'][L=='en'],z['ok_wl27'][L=='en']; ck('61','pierde',(o[0]&~o[1]).sum(),512,0); ck('61','gana',(~o[0]&o[1]).sum(),409,0)
for a,w in(('wl27',2.2),('int4',7.6)): ck('61','peor documento '+a,pc((P[a]-P['fp16'])[L=='en'].max()),w,.06)
# 512 contra 409: prueba emparejada por texto, no estaba
m=(o[1].astype(int)-o[0].astype(int)).sum(1); s=np.array([ (m*rng.choice([-1,1],len(m))).sum() for _ in range(20000)]); print('61 NUEVO aciertos en ingles, neto',m.sum(),'p por signos de texto',(abs(s)>=abs(m.sum())).mean())
# 63
z=np.load('combinado_05B/resultados.npz'); n=lambda b,p='examen':z[f'{p}.nll.{b}'].astype('d').mean(1); pp=[slice(i*60,i*60+60) for i in range(3)]
for b,p in(('uniforme',36.63),('actual',31.11),('capas',27.93),('vocab_en',31.37),('vocab',27.11),('ambos',24.58),('awq',15.65)): ck('63','PPL '+b,np.exp(np.mean([n(b)[q].mean() for q in pp])),p,.006)
for b,w in(('capas',(-10.2,-10.9,-9.6)),('vocab',(-12.9,-13.4,-12.3)),('ambos',(-21.0,-21.7,-20.2))):
    for a,v,e in zip(('','ic-','ic+'),media([(n(b)-n('actual'))[q] for q in pp]),w): ck('63',f'{b}/actual {a}',v,e,.12)
ck('63','documentos mejores',(n('ambos')<n('actual')).sum(),180,0)
# 66
z=np.load('wl28_salida/resultados3.npz'); L=z['idioma']; GR=z['grupo']; D=['en','es','zh','ko','ar','hi']; fu=['fr','de','ja','ru','codigo']; f=lambda k:z[k].astype('d').mean(1); med=lambda v,l:np.mean([v[L==a].mean() for a in l])
for b,p,k in(('q4im',.24,4.08),('mix_337',.01,.64),('q5im',.11,1.24),('q5',.30,4.29),('q6',.06,.86),('q6im',-.01,.39)): ck('66',f'{b} PPL',pc(med(f('nll_'+b)-f('nll_orig'),D)),p,.006); ck('66',f'{b} KL',1000*med(f('kl_'+b),D),k,.006)
for b,l,r in(('q5im',D,.51),('q4im',D,.16),('q6',D,.74),('q5',fu,.38),('q5im',fu,1.23),('q6',fu,1.67)): ck('66',f'razon KL {b} {len(l)}',med(f('kl_mix_337'),l)/med(f('kl_'+b),l),r,.006)
i=np.isin(L,D); ck('66','textos con menos KL',(f('kl_mix_337')<f('kl_q5im'))[i].sum(),239,0); ck('66','textos con menos PPL',(f('nll_mix_337')<f('nll_q5im'))[i].sum(),142,0)
# 69
e=J('rondas_05B/examen.json')['nll']; e={k:np.array(v) for k,v in e.items()}; tres('69','rondas/sencillo',e['rondas']-e['sencillo'],(-3.3,-3.7,-2.9),.06,.06); tres('69','una pasada/sencillo',e['una_pasada_medida']-e['sencillo'],(-.9,-1.4,-.5),.06,.06)
# 70
A='compensacion_05B/textos_nuevos/'; T=J(A+'textos.json'); I=np.array([x['idioma'] for x in T]); PA=np.array([x['parte'] for x in T]); N=lambda b:np.load(A+b.replace('/','/sellado/')+'.npy').astype('d'); q=[(PA=='examen')&(I==l) for l in('en','es','zh')]; qn=[(PA=='noticias')&(I==l) for l in('en','es','zh')]
def dos(a,b,w,Q=q,sec='70',t=.03):
    for n_,v,e in zip(('','ic-','ic+'),media([(N(a)-N(b))[s] for s in Q]),w): ck(sec,f'{a}/{b} {n_}',v,e,t if n_ else .006)
O='wiki/orig'
for b,w in(('wiki/comps4',3.97),('tres/comps4',2.05),('wiki/compn4',4.54),('tres/compn4',2.32),('wiki/gptqf4',16.13),('tres/gptqf4',7.29),('wiki/comps3',18.33),('tres/comps3',8.12),('wiki/gptq_of',20.51),('wiki/awq_of',19.10),('tres/uni4',4.70),('tres/rot4',3.67)): dos(b,O,(w,))
dos('wiki/comps3','wiki/gptqf4',(1.90,1.28,2.53)); dos('wiki/comps4','wiki/gptqf4',(-10.47,-11.0,-9.94)); dos('tres/comps3','tres/gptqf4',(.78,)); dos('tres/comps4','tres/gptqf4',(-4.88,-5.2,-4.5),t=.06); dos('tres/comps4','tres/gptqf4',(-5.93,),qn); dos('wiki/compn4','wiki/gptq4',(-15.67,))
# 71
A='exl3_05B/'; T=J(A+'textos.json'); I=np.array([x['idioma'] for x in T]); PA=np.array([x['parte'] for x in T]); E={b:np.load(A+f'resultados/sellado/{b}.npy').astype('d')[0] for b in('exl3_3','exl3_4','comps3','comps4')}
for parte,a,b,w in(('examen','comps3','exl3_3',(.969,.953,.986)),('examen','comps4','exl3_4',(1.007,.987,1.028)),('noticias','comps3','exl3_3',(1.016,.995,1.039)),('noticias','comps4','exl3_4',(1.004,.977,1.031))):
    U=[np.flatnonzero((PA==parte)&(I==l)) for l in('en','es','zh')]; rr=[u[rng.integers(0,len(u),(20000,len(u)))] for u in U]; M=lambda v:(np.mean([v[u].mean() for u in U]),np.mean([v[r].mean(1) for r in rr],0)); x_,y_=M(E[a]),M(E[b])
    for n_,v,e in zip(('','ic-','ic+'),(x_[0]/y_[0],*np.quantile(x_[1]/y_[1],[.025,.975])),w): ck('71',f'{parte} {a}/{b} {n_}',v,e,.0025 if n_ else .0006)
# sueltas
mc=lambda a,b:min(1,2*sum(comb(a+b,i) for i in range(min(a,b)+1))/2**(a+b)); ck('38','p de 25/14',mc(25,14),.11,.006); ck('38','p de 4/0',mc(4,0),.125,1e-9); ck('5','p de 5/5',mc(5,5),1,1e-9); ck('62','p de 118/70',mc(118,70),.0006,.0001); ck('58','cota con 0 de 640',100*(1-.05**(1/640)),.47,.006)
mal=[r for r in F if not r[4]]; print(len(F),'cifras;',len(F)-len(mal),'coinciden'); [print('  NO CUADRA',*r[:4]) for r in mal]
s={}; [s.setdefault(r[0],[0,0]) for r in F]
for r in F: s[r[0]][0]+=r[4]; s[r[0]][1]+=1
print('por seccion',s); json.dump([dict(seccion=r[0],que=r[1],recalculado=round(r[2],5),escrito=r[3],coincide=bool(r[4])) for r in F],open('auditoria/37/cifras37.json','w'),indent=0,ensure_ascii=False)
