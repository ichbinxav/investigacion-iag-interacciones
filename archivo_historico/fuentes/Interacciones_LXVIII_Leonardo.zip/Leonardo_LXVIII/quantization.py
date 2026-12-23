"""Simulated symmetric group quantization. Dequantized BF16 weights remain in memory.
Measures quality effects, not packed storage/kernel speed."""
import re
def apply(model,mode):
 import torch
 m=re.fullmatch(r'(nearest|balanced)([2348])',mode);assert m,mode
 kind,bits=m.group(1),int(m.group(2));levels=2**(bits-1)-1
 total=0;err2=0.;ref2=0.
 with torch.no_grad():
  for layer in model.modules():
   if not isinstance(layer,torch.nn.Linear):continue
   w=layer.weight
   if w.shape[-1]%64:raise ValueError('unexpected incomplete group')
   for start in range(0,len(w),256):
    chunk=w[start:start+256];v=chunk.float().reshape(-1,64)
    scale=(v.abs().amax(dim=1,keepdim=True)/levels).clamp(min=1e-12)
    z=(v/scale).clamp(-levels,levels)
    if kind=='nearest':q=z.round()
    else:
     low=z.floor();r=z-low;k=(z.sum(-1).round()-low.sum(-1)).long().clamp(0,64)
     order=r.argsort(dim=1,descending=True,stable=True)
     rank=order.argsort(dim=1)
     q=low+(rank<k[:,None])
    vhat=q*scale
    err2+=(v-vhat).square().sum().item();ref2+=v.square().sum().item();total+=v.numel()
    chunk.copy_(vhat.reshape_as(chunk).to(w.dtype))
 return dict(mode=mode,bits=bits,quantized_parameters=total,relative_weight_rmse=(err2/max(ref2,1e-30))**.5,storage='dequantized BF16; no packed-weight speed or memory claim')
