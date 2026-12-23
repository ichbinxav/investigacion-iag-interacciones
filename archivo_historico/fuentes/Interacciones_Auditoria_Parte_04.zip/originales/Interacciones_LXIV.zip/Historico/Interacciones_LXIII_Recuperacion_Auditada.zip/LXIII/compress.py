import os,json,time,torch
from llmlingua import PromptCompressor
torch.set_num_threads(2)
ll=PromptCompressor(model_name='/tmp/llmlingua-2-bert-base-multilingual-cased-meetingbank',device_map='cpu',use_llmlingua2=True,model_config={'trust_remote_code':False,'torch_dtype':torch.float32},llmlingua2_config={'max_batch_size':2})
d=json.load(open('words.json'))
t=time.perf_counter();cpu=time.process_time()
r=ll.compress_prompt_llmlingua2(['\n'.join(d['examples'])],rate=.25)
json.dump(dict(text=r['compressed_prompt'],seconds=time.perf_counter()-t,cpu=time.process_time()-cpu),open('compressed.json','w'))
