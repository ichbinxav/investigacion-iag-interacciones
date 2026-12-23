import sys; sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
import types, numpy as np, torch
from comun import *
from magro import carga
print('memoria sin transformers', round(memoria(),3))
from transformers import Qwen2Config, Qwen2ForCausalLM
torch.manual_seed(0); c=Qwen2Config(vocab_size=10000,hidden_size=128,intermediate_size=256,num_hidden_layers=3,num_attention_heads=4,num_key_value_heads=2,tie_word_embeddings=True,rope_theta=1e6,rms_norm_eps=1e-6)
d='/private/tmp/claude-501/s/042050857586/scratchpad/rondas/cpu/mini'; Qwen2ForCausalLM(c).to(torch.bfloat16).save_pretrained(d); X=np.random.default_rng(0).integers(0,10000,(6,65)); x=torch.from_numpy(X)
for t in (torch.float32,torch.bfloat16):
    a=carga(d,'cpu',t); b=Qwen2(d,'cpu',t); u=a.model(x[:,:-1],use_cache=False).last_hidden_state; v=b(x[:,:-1]); print(t,'estados identicos bit a bit',torch.equal(u,v),float((u-v).abs().max()))
    s=types.SimpleNamespace(m=b,w=b.w,dev='cpu'); r=Banco.eval(s,X); q=[float(torch.nn.functional.cross_entropy(a(y[None,:-1]).logits[0].float(),y[1:])) for y in x]; print('  perdida, dif max',np.abs(r-q).max())
