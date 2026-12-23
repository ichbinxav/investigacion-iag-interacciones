# Piloto: los dos brazos con GPTQ-Int4 oficial (descomprimido) sobre el mismo prefijo de preguntas y lotes de 2 que la campana.
# Los otros dos brazos (16 bits) ya estan guardados. Tope: 45 s de generacion.
from comun4 import *; import time,torch
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
from transformers import AutoModelForCausalLM, AutoTokenizer
import st
t=time.time(); torch.set_num_threads(1); MD=st.W+'model'
tok=AutoTokenizer.from_pretrained(MD,padding_side='left')
model=AutoModelForCausalLM.from_pretrained(MD,dtype=torch.bfloat16).eval()
f=st.ST(st.GPTQ); err=[]
with torch.no_grad():
    for l in range(24):
        for m in st.MODS:
            k=f'model.layers.{l}.{m}'; q=st.q_gptq(f,k).astype(np.float32)-8
            s=f.raw(k+'.scales').view(np.float16).astype(np.float32)
            assert (f.raw(k+'.g_idx')==np.arange(len(q))//128).all()
            w=torch.from_numpy((q*np.repeat(s,128,0)).T.copy()); p=model.get_submodule(k).weight
            err.append(float((w-p.float()).norm()/p.float().norm())); p.copy_(w.to(torch.bfloat16))
            if k+'.bias' in f.h: model.get_submodule(k).bias.copy_(torch.from_numpy(f.raw(k+'.bias').view(np.float16).copy()).to(torch.bfloat16))
print('error relativo de pesos, min/mediana/max',min(err),np.median(err),max(err),'carga',time.time()-t,flush=True); assert max(err)<.35
model=model.to('mps'); R=common.choose(common.load(),400); eos=model.generation_config.eos_token_id; stop=set(eos if isinstance(eos,list) else [eos])
hecho={m:common.read_lines(f'gptq_{m}.jsonl') for m in ('E','full')}; t=time.time()
for i in range(0,400,2):
    for m in ('E','full'):
        lote=R[i:i+2]
        if all(s['id'] in hecho[m] for s in lote): continue
        t1=time.time()
        P=[tok.apply_chat_template([dict(role='user',content=common.text(s,common.render(s,m)))],tokenize=False,add_generation_prompt=True) for s in lote]
        x=tok(P,return_tensors='pt',padding=True,add_special_tokens=False).to('mps')
        with torch.inference_mode(): g=model.generate(**x,do_sample=False,max_new_tokens=32,pad_token_id=tok.pad_token_id)
        with open(f'gptq_{m}.jsonl','a') as h:
            for s,mask,z in zip(lote,x.attention_mask,g):
                z=z[x.input_ids.shape[1]:].tolist(); z=z[:next((j+1 for j,q in enumerate(z) if q in stop),len(z))]
                h.write(json.dumps(dict(id=s['id'],answer=tok.decode(z,skip_special_tokens=True).strip(),input=int(mask.sum()),output=len(z),seg=(time.time()-t1)/2),ensure_ascii=False)+'\n')
    if time.time()-t>45: break
print('hasta',i+2,'generacion',time.time()-t)
