import os
import gc
import json
from pathlib import Path
import numpy as np
import torch
from transformers.models.qwen2.modeling_qwen2 import Qwen2DecoderLayer, Qwen2Config, Qwen2RMSNorm
from ranges import ModelRanges
from compare import PARENT, ids, batch, steps

def audit_layers():
    model=ModelRanges('BF16')
    root=model.root.parent/'official'
    root.mkdir(exist_ok=True)
    model.root=root
    config=Qwen2Config.from_json_file(PARENT/'qwen/config.json')
    config._attn_implementation='eager'
    torch.set_num_threads(2)
    positions=torch.arange(steps)
    mask=torch.zeros(1,1,steps,steps)
    mask.masked_fill_(torch.ones(steps,steps,dtype=torch.bool).triu(1),float('-inf'))
    rows=[]
    for layer in (0,26,27):
        prefix=f'model.layers.{layer}.'
        tensors=[key for key in model.entries if key.startswith(prefix)]
        jobs=model.chunks(tensors)
        model.download(jobs)
        with torch.device('meta'):
            official=Qwen2DecoderLayer(config,layer)
        def weight(key):
            return torch.from_numpy(model.as_float(key,model.tensor(key,jobs)))
        class StreamLinear(torch.nn.Module):
            def __init__(self, base):
                super().__init__()
                self.base=base
            def forward(self,x):
                bias_key=self.base+'.bias'
                bias=weight(bias_key) if bias_key in model.entries else None
                return torch.nn.functional.linear(x,weight(self.base+'.weight'),bias)
        for key,module in list(official.named_modules()):
            if isinstance(module,torch.nn.Linear):
                parent,field=key.rsplit('.',1)
                setattr(official.get_submodule(parent),field,StreamLinear(prefix+key))
            elif isinstance(module,Qwen2RMSNorm):
                module.weight=torch.nn.Parameter(weight(prefix+key+'.weight'),requires_grad=False)
        # Recreate the officially computed RoPE buffers on CPU.
        from transformers.models.qwen2.modeling_qwen2 import Qwen2RotaryEmbedding
        official.self_attn.rotary_emb=Qwen2RotaryEmbedding(config=config,device='cpu')
        if layer==0:
            previous=np.load(PARENT/'qwen/inputs.npy').reshape(41,24,3584)[np.r_[0:4,20:26]]
        else:
            previous=np.load(PARENT/'qwen'/f'state{layer-1}.npy',mmap_mode='r')[0].copy().reshape(batch,steps,3584)
        with torch.inference_mode():
            output=official(torch.from_numpy(previous),attention_mask=mask,position_ids=positions[None,:],cache_position=positions,use_cache=False)[0]
        for job in jobs:
            model.path(job).unlink()
        reference=np.load(PARENT/'qwen'/f'state{layer}.npy',mmap_mode='r')[0]
        error=output.numpy().reshape(reference.shape)-reference
        result=dict(layer=layer,max_abs=float(abs(error).max()),relative_l2=float(np.linalg.norm(error)/np.linalg.norm(reference)))
        rows.append(result)
        print(result,flush=True)
        Path('official_audit.json').write_text(json.dumps(rows,indent=2))
        del official, previous, reference
        gc.collect()
if __name__=='__main__':
    audit_layers()
