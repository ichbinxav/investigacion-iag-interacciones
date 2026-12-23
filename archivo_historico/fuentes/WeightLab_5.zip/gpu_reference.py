"""Optional, untested CUDA reference for local Hugging Face snapshots, single GPU.
python gpu_reference.py /path/to/snapshot ids.npy
ids are an integer array [1,T] encoded with that same model's tokenizer.
Not a WeightLab binary reader. No download and no custom remote code.
"""
import json,sys,time,resource,platform
import numpy as np
import torch,transformers
torch.manual_seed(42)
m=transformers.AutoModelForCausalLM.from_pretrained(sys.argv[1],local_files_only=True,trust_remote_code=False,torch_dtype='auto').eval().to('cuda')
x=torch.as_tensor(np.load(sys.argv[2]),dtype=torch.long,device='cuda')
assert x.ndim==2 and x.size(0)==1
def stamp():
 torch.cuda.synchronize()
 return time.perf_counter()
rows=[]
with torch.inference_mode():
 for i in range(6):
    torch.cuda.reset_peak_memory_stats()
    a=stamp()
    y=m(input_ids=x,use_cache=True)
    token=y.logits[:,-1].argmax(-1,keepdim=True);b=stamp()
    for _ in range(32):
        y=m(input_ids=token,past_key_values=y.past_key_values,use_cache=True)
        token=y.logits[:,-1].argmax(-1,keepdim=True)
    c=stamp()
    rows.append(dict(ttft_s=b-a,tokens_s=32/(c-b),allocated_bytes=torch.cuda.max_memory_allocated(),reserved_bytes=torch.cuda.max_memory_reserved()))
    del y,token
print(json.dumps(dict(gpu=torch.cuda.get_device_name(),torch=torch.__version__,cuda=torch.version.cuda,transformers=transformers.__version__,system=platform.platform(),rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,length=x.size(1),runs=rows[1:])))
