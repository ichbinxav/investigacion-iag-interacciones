# Solo la mitad de DESARROLLO de MuSiQue: ¿caben 2.000 preguntas sin subpregunta compartida? ¿cuantas fichas ocupan?
from comun4 import *; import hashlib,re
from tokenizers import Tokenizer
R=[json.loads(l) for l in open(B+'nucleo_comun/datos_nuevos/musique/desarrollo.jsonl')]
print(len(R),list(R[0]),R[0]['id'],list(R[0]['paragraphs'][0]))
o=sorted(R,key=lambda r:hashlib.sha256(('cuatro-'+r['id']).encode()).hexdigest()); us=set();tit=set();el=[];el2=0
for r in o:
    s=set(re.findall(r'\d+',r['id'].split('__',1)[1]))
    if s&us: continue
    us|=s;el.append(r)
    t={p['title'] for p in r['paragraphs'] if p['is_supporting']}
    if not t&tit: tit|=t;el2+=1
print('sin subpregunta compartida',len(el),'| y sin titulo necesario compartido',el2)
T=Tokenizer.from_file('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/tokenizer.json')
f=lambda ps:len(T.encode('\n'.join(p['title']+'\n'+p['paragraph_text'] for p in ps)).ids)
a=np.array([f(r['paragraphs']) for r in el[:200]]);b=np.array([f([p for p in r['paragraphs'] if p['is_supporting']]) for r in el[:200]])
print('fichas con todo: media %.0f max %d; solo lo necesario: %.0f; parrafos %.1f'%(a.mean(),a.max(),b.mean(),np.mean([len(r['paragraphs']) for r in el[:200]])))
