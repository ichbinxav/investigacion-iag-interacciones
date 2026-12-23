import sys; sys.path.insert(0,"/private/tmp/claude-501/s/042050857586/scratchpad/politicas")
import common, json, statistics
from transformers import AutoTokenizer
MD='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model'
tok=AutoTokenizer.from_pretrained(MD, local_files_only=True, padding_side='left')
rows=common.choose(common.load(),3205)
sample=rows[:200]
out={}
for m in common.METHODS:
    L=[len(tok(tok.apply_chat_template([dict(role='user',content=common.text(s,common.render(s,m)))],tokenize=False,add_generation_prompt=True),add_special_tokens=False).input_ids) for s in sample]
    out[m]=dict(mean=statistics.mean(L),median=statistics.median(L),mx=max(L))
    print(m, round(out[m]['mean'],1), out[m]['median'], out[m]['mx'], flush=True)
json.dump(out,open('tokstats.json','w'),indent=1)
