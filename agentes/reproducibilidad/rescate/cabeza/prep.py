import json,hashlib,numpy as np,sys
from pathlib import Path
from transformers import AutoTokenizer
MP="/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model"
DP=Path("/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/data")
OUT=Path("/private/tmp/claude-501/s/042050857586/scratchpad/cabeza/data")
tok=AutoTokenizer.from_pretrained(MP,local_files_only=True,trust_remote_code=False)
rep={}
for split in ("dev","test"):
    texts=[json.loads(l)['text'] for l in (DP/(split+'.jsonl')).open() if l.strip()]
    ids=tok('\n\n'.join(texts),add_special_tokens=False,return_attention_mask=False)['input_ids']
    a=np.array(ids,dtype=np.int64)
    np.save(OUT/f"{split}_full.npy",a)
    rep[split]={'docs':len(texts),'tokens':int(a.size),
                'sha256_full':hashlib.sha256(a.tobytes()).hexdigest(),
                'max_id':int(a.max()),'n_ge_24576':int((a>=24576).sum()),
                'frac_ge_24576':float((a>=24576).mean())}
    print(split,rep[split],flush=True)
(OUT/"prep_report.json").write_text(json.dumps(rep,indent=2))
