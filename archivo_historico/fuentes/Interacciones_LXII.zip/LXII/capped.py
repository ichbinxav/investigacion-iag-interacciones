from gen import *
torch.set_num_threads(2)
t=AutoTokenizer.from_pretrained('/tmp/t562',local_files_only=True)
m=T5ForConditionalGeneration.from_pretrained('/tmp/t562',torch_dtype=torch.bfloat16,local_files_only=True).eval()
path='capped.jsonl';n=sum(1 for _ in open(path)) if os.path.exists(path) else 0
with open(path,'a') as f,torch.inference_mode():
 for l,((i,q,d,a),line) in enumerate(zip(rows(),open('sets.jsonl'))):
    if l<n:continue
    if l==100:break
    j,sets=json.loads(line);assert i==j;out={}
    for mode in ('full','mix'):
        p='Answer the question with a short answer.\nQuestion: '+q+'\nContext: '+'\n'.join(d[l] for l in sets[mode])+'\nAnswer:'
        x=t(p,return_tensors='pt',truncation=False,verbose=False).input_ids
        if x.size(1)<=512:continue
        s=t('Answer:',return_tensors='pt').input_ids
        assert torch.equal(x[:,-s.size(1):],s)
        x=torch.cat([x[:,:512-s.size(1)],s],1)
        y=m.generate(input_ids=x,attention_mask=torch.ones_like(x),max_new_tokens=12,num_beams=1,do_sample=False)
        out[mode]=t.decode(y[0],skip_special_tokens=True)
    f.write(json.dumps([i,out])+'\n');f.flush()
