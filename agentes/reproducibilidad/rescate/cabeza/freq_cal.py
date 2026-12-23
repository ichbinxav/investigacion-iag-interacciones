import json,hashlib,numpy as np
from pathlib import Path
from transformers import AutoTokenizer
MP="/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model"
DP=Path("/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/data")
OUT=Path("/private/tmp/claude-501/s/042050857586/scratchpad/cabeza/data")
tok=AutoTokenizer.from_pretrained(MP,local_files_only=True,trust_remote_code=False)
texts=[json.loads(l)['text'] for l in (DP/'cal.jsonl').open() if l.strip()]
cnt=np.zeros(151936,dtype=np.int64)
B=2000; tot=0
for i in range(0,len(texts),B):
    ids=tok('\n\n'.join(texts[i:i+B]),add_special_tokens=False,return_attention_mask=False)['input_ids']
    np.add.at(cnt,np.array(ids,dtype=np.int64),1); tot+=len(ids)
np.save(OUT/"cal_counts.npy",cnt)
seen=(cnt>0)
print("tokens cal:",tot,"ids distintos:",int(seen.sum()),"sha256 cuentas:",hashlib.sha256(cnt.tobytes()).hexdigest())
print("vistos en banda baja (<24576):",int(seen[:24576].sum()),"de 24576")
print("vistos en banda alta:",int(seen[24576:].sum()),"de 127360")
m=cnt/tot
print("masa de probabilidad en banda baja:",float(m[:24576].sum()))
for k in (1024,4096,8192,16384,24576,32768,65536):
    o=np.argsort(-cnt)[:k]; print(f"  top-{k} filas por frecuencia cubren {float(m[o].sum()):.5f} de las ocurrencias")
