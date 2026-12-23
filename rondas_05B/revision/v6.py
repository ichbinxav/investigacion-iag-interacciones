import json,re,numpy as np
from tokenizers import Tokenizer
R="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
M='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/'
E={k:np.array(v) for k,v in json.load(open(R+'rondas_05B/examen.json'))['nll'].items()}
x=json.load(open(R+'vectores_05B/out/ppl_dev_152_512_original.json'));k=[a for a in x if isinstance(x[a],list) and len(x[a])==512];print({a:(b if not isinstance(b,list) else len(b)) for a,b in x.items()})
for a in k:
    v=np.array(x[a]);print(a,'dif media/max con original del examen',float((v-E['original']).mean()),float(abs(v-E['original']).max()),'ppl',np.exp(v.mean()))
c=json.load(open(R+'compensacion_05B/resultados/codec3.json'));print({a:(b if not isinstance(b,list) else len(b)) for a,b in c.items()})
T=Tokenizer.from_file(M+'model/tokenizer.json')
tx={s:[json.loads(l)['text'] for l in open(M+f'data/{s}.jsonl') if l.strip()] for s in('cal','dev')}
it=lambda t:bool(re.match(r'^= [^=].* =$',t.strip())) and not t.strip().startswith('= =')
t={s:{y.strip() for y in v if it(y)} for s,v in tx.items()};print({s:len(v) for s,v in t.items()},'comunes',t['cal']&t['dev'])
e=T.encode('\n\n'.join(tx['dev']),add_special_tokens=False);off=[o[0] for o in e.offsets]
st=[];p=0
for y in tx['dev']:
    if it(y):st.append(p)
    p+=len(y)+2
art=np.searchsorted(st,[off[(152+i)*257+128] for i in range(512)],'right')
a151=np.searchsorted(st,off[151*257+128],'right');print('articulos en examen',len(set(art)),'ventanas del articulo tambien presente en la 151',int((art==a151).sum()))
u=np.unique(art);n=np.array([(art==k).sum() for k in u])
for b in('sencillo','una_pasada_medida','una_ronda_nueva'):
    d=E['rondas']-E[b];s=np.array([d[art==k].sum() for k in u]);r=np.random.default_rng(11);i=r.integers(0,len(u),(20000,len(u)));q=s[i].sum(1)/n[i].sum(1);print('rondas/',b,'por articulo',[round(100*(np.exp(v)-1),2) for v in(d.mean(),*np.quantile(q,[.025,.975]))],'articulos mejor',int((s<0).sum()),'de',len(u))
