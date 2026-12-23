from gen import *
from llmlingua import PromptCompressor
torch.set_num_threads(2)
ll=PromptCompressor(model_name='/tmp/llmlingua-2-bert-base-multilingual-cased-meetingbank',device_map='cpu',use_llmlingua2=True,model_config={'trust_remote_code':False,'torch_dtype':torch.float32},llmlingua2_config={'max_batch_size':6})
g=model();path='official.jsonl';n=sum(1 for _ in open(path)) if os.path.exists(path) else 0
with open(path,'a') as f:
 for i,q,d,a in itertools.islice(rows(),n,int(os.environ.get('LIMIT',100))):
    t=time.perf_counter();cpu=time.process_time()
    r=ll.compress_prompt_llmlingua2(d,rate=.5)
    elapsed=time.perf_counter()-t;c=time.process_time()-cpu
    v=g(q,r['compressed_prompt'])
    f.write(json.dumps([i,a,v,elapsed,c,r['compressed_prompt']])+'\n');f.flush()
