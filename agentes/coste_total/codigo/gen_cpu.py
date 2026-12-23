"""Genera en CPU tres brazos: contexto completo, E y recorte (principio del contexto hasta los tokens de E).
Reanudable. Uso: gen_cpu.py N segundos_maximos E,recorte[,full]"""
import os,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
from comun import *
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
N=int(sys.argv[1]);TOPE=float(sys.argv[2]);BRAZOS=sys.argv[3].split(',');t0=time.time()
torch.set_num_threads(2);torch.manual_seed(0)
tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
model=AutoModelForCausalLM.from_pretrained(MODEL,dtype=torch.float32,local_files_only=True).eval()
stop=model.generation_config.eos_token_id;stop=set(stop if isinstance(stop,list) else [stop])
rows=load()[:N];paths={m:RES+f'cpu_{m}.jsonl' for m in ('E','recorte','full')}
done={m:lines(p) for m,p in paths.items()}
def chat(u): return tok.apply_chat_template([dict(role='user',content=u)],tokenize=False,add_generation_prompt=True)
def ntok(x): return len(tok(x,add_special_tokens=False).input_ids)
def contexto(s,m):
    if m!='recorte': return render(s,m)
    # mismo presupuesto por pregunta: tokens del contexto de E
    k=ntok(render(s,'E'));c=render(s,'full');ids=tok(c,add_special_tokens=False,return_offsets_mapping=True)
    off=ids['offset_mapping'];return c[:off[min(k,len(off))-1][1]]
with torch.inference_mode():
    for s in rows:
        for m in BRAZOS:
            if s['id'] in done[m]: continue
            if time.time()-t0>TOPE: print('tope',{a:len(b) for a,b in done.items()});sys.exit()
            c=contexto(s,m);p=chat(text(s,c));x=tok(p,return_tensors='pt',add_special_tokens=False)
            t=time.time();cp=time.process_time()
            g=model.generate(**x,do_sample=False,max_new_tokens=32,pad_token_id=tok.pad_token_id)
            ids=g[0,x.input_ids.shape[1]:].tolist();ids=ids[:next((j+1 for j,u in enumerate(ids) if u in stop),len(ids))]
            a=tok.decode(ids,skip_special_tokens=True).strip()
            r=dict(id=s['id'],domain=s['domain'],answer=a,em=exact(a,s['gold']),cont=contains(a,s['gold']),input=x.input_ids.shape[1],output=len(ids),wall=round(time.time()-t,3),cpu=round(time.process_time()-cp,3))
            if m=='recorte': r['contexto_chars']=len(c)
            with open(paths[m],'a') as f: f.write(json.dumps(r,ensure_ascii=False)+'\n')
            done[m][s['id']]=r
print('completo',{a:len(b) for a,b in done.items()})
