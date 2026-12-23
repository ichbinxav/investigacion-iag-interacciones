import json,numpy as np,re,hashlib
W="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/rondas_05B/"
M='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/'
z=np.load(W+'ventanas.npz');P={k:z[k] for k in z.files};P['cal_usada']=P['calibracion'][::2]
for n in(24,12,8):
    S={k:{w[j:j+n].tobytes() for w in v for j in range(v.shape[1]-n+1)} for k,v in P.items()}
    print(n,{f'{a}/{b}':len(S[a]&S[b]) for a,b in(('calibracion','validacion'),('calibracion','examen'),('validacion','examen'),('escalas','examen'),('viejas','examen'),('viejas','validacion'))})
from tokenizers import Tokenizer
T=Tokenizer.from_file(M+'model/tokenizer.json')
def tit(ls):return [l.strip() for l in ls if re.match(r'^ = [^=].*[^=] = \s*$',l)]
d={s:[json.loads(l)['text'] for l in open(M+f'data/{s}.jsonl') if l.strip()] for s in('cal','dev')}
t={s:set(x.strip() for y in v for x in tit(y.split('\n'))) for s,v in d.items()};print('titulos',{k:len(v) for k,v in t.items()},'comunes',t['cal']&t['dev'])
ids=np.array(T.encode('\n\n'.join(d['dev']),add_special_tokens=False).ids);print('examen = dev 152..663',(ids[152*257:664*257].reshape(512,257)==P['examen']).all())
# articulos: titulo dentro de ventana
art=[];a=0
for i in range(664):
    s=T.decode(ids[i*257:(i+1)*257].tolist())
    if tit(s.split('\n')):a+=1
    if i==151:print('articulo en 151',a,)
    if i>=152:art.append(a)
print('articulos examen',len(set(art)),'primero',art[0],'ventanas del articulo que cruza',art.count(art[0]))
art=np.array(art);E=json.load(open(W+'examen.json'))['nll']
for a,b in(('rondas','sencillo'),('rondas','una_pasada_medida')):
    x=np.array(E[a])-np.array(E[b]);u=np.unique(art);s=np.array([x[art==k].sum() for k in u]);c=np.array([(art==k).sum() for k in u]);r=np.random.default_rng(11);i=r.integers(0,len(u),(20000,len(u)));q=s[i].sum(1)/c[i].sum(1);print(a,b,'por articulo',len(u),[round(100*(np.exp(v)-1),2) for v in(x.mean(),*np.quantile(q,[.025,.975]))])
