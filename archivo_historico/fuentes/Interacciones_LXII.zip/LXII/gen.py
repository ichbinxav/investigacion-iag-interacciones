import os,json,time,sys,torch,itertools,pyarrow.parquet as pq
from transformers import T5ForConditionalGeneration,AutoTokenizer
torch.set_num_threads(3)
def rows():
 for k,b in enumerate(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=100)):
    if k>=75:break
    if k<55:continue
    for j,s in enumerate(b.to_pylist()):
        d=[x+'\n'+''.join(y) for x,y in zip(s['context']['title'],s['context']['sentences'])]
        yield 100*k+j,s['question'],d,s['answer']
def model():
 t=AutoTokenizer.from_pretrained('/tmp/t562',local_files_only=True)
 m=T5ForConditionalGeneration.from_pretrained('/tmp/t562',torch_dtype=torch.bfloat16,local_files_only=True).eval()
 @torch.inference_mode()
 def generate(q,context):
    p='Answer the question with a short answer.\nQuestion: '+q+'\nContext: '+context+'\nAnswer:'
    t0=time.perf_counter();cpu=time.process_time()
    x=t(p,return_tensors='pt',truncation=False,verbose=False)
    y=m.generate(**x,max_new_tokens=12,num_beams=1,do_sample=False,use_cache=True)
    ans=t.decode(y[0],skip_special_tokens=True)
    return [ans,x.input_ids.size(1),y.size(1)-1,time.perf_counter()-t0,time.process_time()-cpu]
 return generate
def main():
 g=model();print('smoke',g('What is the capital of France?','Paris is the capital of France.'),flush=True)
 if 'smoke' in sys.argv:return
 path='gen.jsonl';done=sum(1 for _ in open(path)) if os.path.exists(path) else 0
 with open(path,'a') as f,open('sets.jsonl') as src:
    for n,(i,q,d,a) in enumerate(rows()):
        line=src.readline()
        while not line:time.sleep(1);line=src.readline()
        j,sets=json.loads(line);assert i==j
        if n<done:continue
        if n>=int(os.environ.get('LIMIT',2000)):break
        order=['full','mix','matched','doc'];order=order[n%4:]+order[:n%4];cache={};out={}
        for m in order:
            c='\n'.join(d[l] for l in sets[m])
            if c not in cache:cache[c]=g(q,c)
            out[m]=cache[c]
        f.write(json.dumps([i,a,out])+'\n');f.flush()
if __name__=='__main__':main()
