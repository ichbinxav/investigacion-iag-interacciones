"""Ahorro de entrada EXACTO de las 21 politicas en las 3.205 preguntas, sin modelo: solo el tokenizador.
Comprueba cada recuento contra 'input' y 'prompt_sha256' guardados por la campana. Uso: ahorro_exacto.py METODO..."""
import os;os.environ['TOKENIZERS_PARALLELISM']='false'
import sys,json,gzip,hashlib
from pathlib import Path
from tokenizers import Tokenizer
C=Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a')
A=Path(__file__).resolve().parent;OUT=A/'ahorro_exacto.json'
tok=Tokenizer.from_file(str(C/'work/mac_campaign/model/tokenizer.json'))
rows=[json.loads(l) for l in gzip.open(C/'outputs/Interacciones_LXX/IX_Lanzar/questions.jsonl.gz','rt',encoding='utf-8')]
assert len(rows)==3205
def render(s,name):  # copia literal de IX_Lanzar/evaluate.py
    t,b=s['titles'],s['sentences'];p=sorted(set(map(tuple,s['plans'][name])))
    return '\n'.join(t[j]+'\n'+''.join(b[j][l] for a,l in p if a==j) for j in sorted(set(a for a,l in p)))
def prompt(s,m):
    return ('<|im_start|>system\nYou are Qwen, created by Alibaba Cloud. You are a helpful assistant.<|im_end|>\n<|im_start|>user\n'
      'Answer the question with the shortest correct answer only.\nQuestion: '+s['question']+'\nContext: '+render(s,m)+'<|im_end|>\n<|im_start|>assistant\n')
D=json.loads(OUT.read_text()) if OUT.exists() else {}
for m in sys.argv[1:]:
    if m in D: continue
    P=[prompt(s,m) for s in rows]
    n=[]
    for i in range(0,len(P),64): n+=[len(e.ids) for e in tok.encode_batch_fast(P[i:i+64],add_special_tokens=False)]
    rec={r['id']:r for r in map(json.loads,(C/f'outputs/Benchmarks/Mac_Qwen/Interacciones/{m}.jsonl').read_text().splitlines())}
    ok=sum(rec[s['id']]['input']==k and rec[s['id']]['prompt_sha256']==hashlib.sha256(p.encode()).hexdigest() for s,p,k in zip(rows,P,n) if s['id'] in rec)
    D[m]=dict(tokens=sum(n),comprobadas=len(rec),coinciden=ok)
    t=OUT.with_suffix('.tmp');t.write_text(json.dumps(D,indent=1));t.replace(OUT);print(m,D[m],flush=True)
