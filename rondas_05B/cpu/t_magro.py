import sys; sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
import torch, tempfile, json, ast
from magro import carga, memoria
print('tras importar torch', round(memoria(),3))
from transformers import Qwen2Config, Qwen2ForCausalLM, AutoModelForCausalLM
c=Qwen2Config(vocab_size=500,hidden_size=128,intermediate_size=256,num_hidden_layers=2,num_attention_heads=4,num_key_value_heads=2,tie_word_embeddings=True,rope_theta=1000000.)
torch.manual_seed(0); m=Qwen2ForCausalLM(c).to(torch.bfloat16); d='/private/tmp/claude-501/s/042050857586/scratchpad/rondas/cpu/mini'; m.save_pretrained(d)
a=AutoModelForCausalLM.from_pretrained(d,dtype=torch.bfloat16).eval(); b=carga(d,'cpu'); x=torch.randint(0,500,(2,40))
with torch.no_grad(): u,v=a(x).logits,b(x).logits
print('identicos',torch.equal(u,v),a.config._attn_implementation,b.config._attn_implementation,len(dict(a.named_parameters()))==len(dict(b.named_parameters())),'mem',round(memoria(),3))
src=open('/private/tmp/claude-501/s/042050857586/scratchpad/rondas/preparar.py').read().split('exec(compile(')[0]
sys.argv=['x','/private/tmp/claude-501/s/042050857586/scratchpad/rondas/cpu','mps']; g={'__file__':'/private/tmp/claude-501/s/042050857586/scratchpad/rondas/preparar.py'}; exec(src,g); ast.parse(g['src'])
for l in g['src'].splitlines():
    if any(z in l for z in ('carga(','VEN','Trozos','tok ')): print('  ',l[:150])
