"""Auditoria 36: campana_4bits y resultados_vocabulario_05B. Solo lee; no carga ningun modelo.
Uso: python -W ignore -I -B verifica.py > salida_verifica.txt"""
import json,hashlib,re,math
from pathlib import Path
import numpy as np
from tokenizers import Tokenizer
R=Path(__file__).resolve().parents[2]; V=R/'resultados_vocabulario_05B'; K=R/'campana_4bits'
W=Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign')
tk=Tokenizer.from_file(str(W/'model/tokenizer.json'))
def tx(s): return [json.loads(l)['text'] for l in (W/f'data/{s}.jsonl').open() if l.strip()]
def cod(t): return tk.encode(t,add_special_tokens=False)
T={s:tx(s) for s in('cal','dev','test')}
print('1. DATOS')
def titulos(ts): return {x.strip() for x in ts if re.fullmatch(r'= [^=].*[^=] =',x.strip())}
A={s:titulos(t) for s,t in T.items()}
P={s:{x.strip() for x in t if len(x.strip())>80} for s,t in T.items()}
print('  articulos',{s:len(a) for s,a in A.items()},'| titulos comunes cal-test',len(A['cal']&A['test']),'cal-dev',len(A['cal']&A['dev']))
print('  parrafos largos comunes cal-test',len(P['cal']&P['test']),'cal-dev',len(P['cal']&P['dev']))
ids={};off={};ini={}
for s in('dev','test'):
    full='\n\n'.join(T[s]);e=cod(full);ids[s]=np.array(e.ids,np.int64);off[s]=np.array([o[0] for o in e.offsets])
    p=0;q=[]
    for x in T[s]:
        if x.strip() in A[s]: q.append(p)
        p+=len(x)+2
    ini[s]=np.array(q)
def h(s,n,L): return hashlib.sha256(ids[s][:n*L].reshape(n,L).tobytes()).hexdigest()
res=json.loads((K/'test/b4-m31/result.json').read_text())
print('  huellas: campana dev/test',h('dev',24,257)==res['dev_sha256'],h('test',128,257)==res['test_sha256'],
 '| vocab dev/test',h('dev',252,513)==json.loads((V/'grid_dev.json').read_text())['tokens_sha256'],h('test',574,513)==json.loads((V/'grid_test.json').read_text())['tokens_sha256'])
def art(s,n,L): return np.searchsorted(ini[s],off[s][np.arange(n)*L+L//2],'right')
ar={'ct':art('test',128,257),'cd':art('dev',24,257),'vt':art('test',574,513),'vd':art('dev',252,513)}
print('  articulos que tocan las ventanas (por su centro): campana dev %d, test %d; vocab dev %d, test %d'%tuple(len(set(ar[k])) for k in('cd','ct','vd','vt')))
print('  test de vocab = %.1f %% de todo el test'%(100*574*513/len(ids['test'])))
def conglom(x,a,B=20000):
    u=np.unique(a);S=np.array([x[a==i].sum() for i in u]);N=np.array([(a==i).sum() for i in u])
    i=np.random.default_rng(36).integers(0,len(u),(B,len(u)));m=S[i].sum(1)/N[i].sum(1);return np.percentile(100*np.expm1(m),[2.5,97.5])
def ingenuo(x):
    e=1.96*x.std(ddof=1)/math.sqrt(len(x));return 100*np.expm1([x.mean()-e,x.mean()+e])
def fila(n,x,a):
    i=ingenuo(x);c=conglom(x,a);print(f'  {n:42s} {100*math.expm1(x.mean()):+9.3f} %  ventanas [{i[0]:+.3f};{i[1]:+.3f}]  articulos [{c[0]:+.3f};{c[1]:+.3f}]  ancho x{(c[1]-c[0])/(i[1]-i[0]):.2f}')
print('2. CAMPANA 4 BITS (intervalo publicado, por ventanas, frente al remuestreo de articulos enteros)')
def N(s,t): return np.array(json.loads((K/s/t/'result.json').read_text())['raw_window_nll'])
fila('PRINCIPAL 2,5 / 4',N('test','b2.5-m15')-N('test','b4-m31'),ar['ct'])
for t in('b4.25-m31','b4-m31','b2.5-m15'): fila(t+' / bf16',N('test',t)-N('test','bf16'),ar['ct'])
fila('4,25 / 4',N('test','b4.25-m31')-N('test','b4-m31'),ar['ct'])
print('3. VOCABULARIO')
G={}
for s in('dev','test'):
    for f in('grid','prot'):
        for r in json.loads((V/f'{f}_{s}.json').read_text())['results']: G[s,r['name']]=r
def d(s,a,b): return np.array(G[s,a]['per_window'],float)[:,0]-np.array(G[s,b]['per_window'],float)[:,0]
for t in('trellis_6','trellis_5','trellis_4','trellis_3','prot_cabeza_frec'): fila('test '+t+' / bf16',d('test',t,'ref_bf16'),ar['vt'])
fila('test frecuencia 3 / uniforme 5',d('test','prot_cabeza_frec','trellis_5'),ar['vt'])
print('4. MAPA DE ANCHURAS NO CONTADO')
c=np.zeros(151936,np.int64)
for i in range(0,len(T['cal']),2000): np.add.at(c,np.array(cod('\n\n'.join(T['cal'][i:i+2000])).ids),1)
orden=np.argsort(-c,kind='stable')
w=G['test','prot_cabeza_frec'];n=np.array(list(w['widths_hist'].values()));p=n/n.sum()
print('  filas vistas en calibracion',int((c>0).sum()),'| bytes declarados',w['table_bytes'],'iguales a uniforme:',w['table_bytes']==G['test','uniforme_3']['table_bytes'])
print('  mapa: 2 bits/fila =',151936*2//8,'bytes (+%.3f %%); entropia = %d bytes'%(100*151936*2/8/w['table_bytes'],-(p*np.log2(p)).sum()*151936/8))
print('5. ANCHURA MEDIA DE LA TABLA Y DEL CUERPO EN LA CAMPANA')
CFG=json.loads((W/'model/config.json').read_text());D=CFG['hidden_size'];F=CFG['intermediate_size'];kv=D//CFG['num_attention_heads']*CFG['num_key_value_heads']
def forma(t):
    if 'embed' in t: return CFG['vocab_size'],D
    if 'k_proj' in t or 'v_proj' in t: return kv,D
    if 'down_proj' in t: return D,F
    if 'gate' in t or 'up_proj' in t: return F,D
    return D,D
for q in('b2.5-m15','b4-m31','b4.25-m31'):
    r=json.loads((K/'test'/q/'result.json').read_text());tot=0;B={0:[0,0,0],1:[0,0,0]}
    for nom,o,l in json.loads((K/'test'/q/'records.json').read_text()):
        z=12+len(nom.encode())+l;tot+=z
        if nom.startswith('weight:'):
            _,t,i=nom.split(':');f,co=forma(t);g=min(128,f-int(i))*(co//128);b=((l-1)/g-2)/16;assert b in(2,3,4)
            y=B[int('embed' in t)];y[0]+=b*g*128;y[1]+=g*128;y[2]+=z
    assert tot==r['payload_bytes']
    print(f'  {q:10s} bytes {tot} (cuadra)  tabla {B[1][0]/B[1][1]:.3f} bits, {B[1][2]} bytes | cuerpo {B[0][0]/B[0][1]:.3f} bits, {B[0][2]} bytes')
print('6. PREDICTOR DEL DANO POR FRECUENCIA (se ajusta solo con los puntos uniformes de dev)')
U={b:G['dev',f'trellis_{b}']['nll']-G['dev','ref_bf16']['nll'] for b in(2,3,4,5,6)}
def seg(m,lo,nh):
    x=np.full(m,lo)
    if nh: x[(np.arange(nh)*m)//nh]=lo+1
    return x
def anch(spec):
    x=np.zeros(151936,int)
    for k,a,b,lo,nh in spec: x[np.arange(a,b) if k=='id' else orden[a:b]]=seg(b-a,lo,nh)
    return x
def pred(x,s):
    n,L=((252,513) if s=='dev' else (574,513));z=ids[s][:n*L].reshape(n,L);eu=np.array([0,0]+[U[b] for b in(2,3,4,5,6)])
    return .5*eu[x[z[:,:-1]]].mean()+.5*eu[x[z[:,1:]]].mean()
for s in('dev','test'):
    for (ss,k),r in G.items():
        if ss==s and k.startswith('prot'):
            x=anch(r['spec']);assert np.array_equal(np.bincount(x,minlength=7)[2:][np.bincount(x,minlength=7)[2:]>0],np.array(list(r['widths_hist'].values())))
            print(f"  {s:4s} {k:24s} medido {r['nll']-G[s,'ref_bf16']['nll']:+.4f}  predicho {pred(x,s):+.4f}")
