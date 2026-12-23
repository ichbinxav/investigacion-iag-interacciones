import gzip,json,time,torch,itertools
from transformers import AutoModelForCausalLM as M,AutoTokenizer as T
P="/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model"
t0=time.time()
tk=T.from_pretrained(P,local_files_only=True); tk.padding_side='left'
docs=[]
for l in gzip.open('../../datos/documentos.jsonl.gz','rt'):
    d=json.loads(l); x=' '.join(d['d'][:5])[:900]
    if len(x)>=800: docs.append((x,d['q']))
    if len(docs)==12: break
tareas={
'corregir':"Rewrite the following text, fixing only spelling and spacing errors. Output only the text.\n\n{x}",
'json':"Extract every person, place and date in this text as a JSON list of objects with keys \"type\", \"value\" and \"sentence\".\n\n{x}",
'resumen':"Summarize this text in three sentences.\n\n{x}",
'pregunta':"Text:\n{x}\n\nQuestion: which people are mentioned and what did each one do? Answer with details.",
'traducir':"Translate this text into Spanish.\n\n{x}",
'charla':"{q} Explain what you know about this topic in your own words.",
'cuento':"Write a short original story inspired by this question: {q}",
'codigo':"Write a Python class that stores the records of a small library (title, author, year) with methods add, remove, search and save. The first search must be: {q}"}
prom=[(k,i,tk.apply_chat_template([{'role':'user','content':v.format(x=x,q=q)}],tokenize=False,add_generation_prompt=True)) for k,v in tareas.items() for i,(x,q) in enumerate(docs)]
prom=[p for p in prom if p[0] in ('traducir','charla','cuento','codigo') and p[1]<8]
dev='mps' if torch.backends.mps.is_available() else 'cpu'
torch.set_num_threads(1)
m=M.from_pretrained(P,local_files_only=True,torch_dtype=torch.float16).to(dev).eval()
print('carga',dev,round(time.time()-t0,1),flush=True)
t1=time.time(); f=open('fichas.jsonl','a')
with torch.no_grad():
    for b in range(0,len(prom),32):
        if time.time()-t1>20: print('corte por tiempo',b); break
        L=prom[b:b+32]; e=tk([p[2] for p in L],return_tensors='pt',padding=True).to(dev)
        o=m.generate(**e,max_new_tokens=96,do_sample=False,repetition_penalty=1.0,temperature=None,top_p=None,top_k=None)
        n=e.input_ids.shape[1]
        for r,(k,i,_) in enumerate(L):
            y=o[r,n:].tolist()
            if 151645 in y: y=y[:y.index(151645)+1]
            f.write(json.dumps(dict(tarea=k,doc=i,ctx=e.input_ids[r][e.attention_mask[r]==1].tolist(),sal=y))+'\n')
        f.flush(); print(b,round(time.time()-t1,1),flush=True)
    # tiempo de una pasada con 1+g fichas y 300 ya guardadas
    from transformers import DynamicCache
    base=torch.randint(1000,50000,(1,300),device=dev); res={}
    for rep in range(8):
        for n in (1,2,3,5,9,17,33):
            c=DynamicCache(); m(base,past_key_values=c,use_cache=True)
            x=torch.randint(1000,50000,(1,n),device=dev)
            if dev=='mps': torch.mps.synchronize()
            s=time.perf_counter(); m(x,past_key_values=c,use_cache=True).logits[0,-1].argmax().item(); 
            if rep: res.setdefault(n,[]).append(time.perf_counter()-s)
        if time.time()-t1>19: break
json.dump(res,open('tiempos.json','w'))
print({k:round(sorted(v)[len(v)//2]*1e3,2) for k,v in res.items()},'ms; total',round(time.time()-t1,1))
