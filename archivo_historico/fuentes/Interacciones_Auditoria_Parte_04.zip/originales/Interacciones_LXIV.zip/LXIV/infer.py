import os,time,numpy as np,onnxruntime as rt
from tokenizers import Tokenizer
from pathlib import Path
class Generator:
 def __init__(self):
  root=Path(os.environ.get('MODEL','/mnt/data/AI'))
  self.tok=Tokenizer.from_file(str(root/'tokenizer.json')).compile()
  opts=rt.SessionOptions();opts.intra_op_num_threads=int(os.getenv('THREADS','2'));opts.inter_op_num_threads=1;opts.enable_cpu_mem_arena=False;opts.enable_mem_pattern=False
  self.enc,self.dec=[rt.InferenceSession(str(root/(k+'_model_quantized.onnx')),opts,providers=['CPUExecutionProvider']) for k in ('encoder','decoder')]
 def __call__(self,p):
  start=time.perf_counter();cpu=time.process_time()
  ids=np.array([self.tok.encode(p).ids],dtype=np.int64);mask=np.ones_like(ids)
  H=self.enc.run(None,dict(input_ids=ids,attention_mask=mask))[0];out=[0];confidence=[]
  for _ in range(12):
   d=self.dec.run(['logits'],dict(input_ids=np.array([out],dtype=np.int64),encoder_attention_mask=mask,encoder_hidden_states=H))[0][0,-1]
   j=int(d.argmax());v=np.partition(d,-2)[-2];confidence.append(float(d[j]-v));out.append(j)
   if j==1:break
  return dict(answer=self.tok.decode(out[1:]),input=int(ids.size),output=len(out)-1,wall=time.perf_counter()-start,cpu=time.process_time()-cpu,margin=min(confidence))
if __name__=='__main__':
 g=Generator();print(g('Answer the question with a short answer.\nQuestion: What is the capital of France?\nContext: Paris is the capital of France.\nAnswer:'))
