import os,json,torch,math
from tokenizers import Tokenizer
from safetensors.torch import load_file
import torch.nn.functional as F
torch.set_num_threads(3)
class Bert:
 def __init__(self,id):
    self.qa=id=='deepset'
    path='/tmp/lxilm/'+id+'.'
    cfg=json.load(open(path+'config.json'));self.cfg=cfg
    self.v=open(path+'vocab.txt').read().splitlines()
    self.t=Tokenizer.from_str(json.dumps(dict(version='1.0',truncation=None,padding=None,added_tokens=[],normalizer=dict(type='BertNormalizer',clean_text=True,handle_chinese_chars=True,strip_accents=None,lowercase=self.qa),pre_tokenizer=dict(type='BertPreTokenizer'),post_processor=None,decoder=None,model=dict(type='WordPiece',unk_token='[UNK]',continuing_subword_prefix='##',max_input_chars_per_word=100,vocab={a:i for i,a in enumerate(self.v)})))).compile()
    self.cls=self.v.index('[CLS]');self.sep=self.v.index('[SEP]')
    self.w=load_file(path+'model.safetensors')
    self.w={k:(x.bfloat16() if x.ndim==2 else x) for k,x in self.w.items()}
 @torch.inference_mode()
 def forward(self,ids,types):
    w=self.w;h=self.cfg['num_attention_heads'];n,m=ids.shape
    def norm(x,k):return F.layer_norm(x.float(),(x.shape[-1],),w[k+'.weight'],w[k+'.bias'],self.cfg['layer_norm_eps']).bfloat16()
    def lin(x,k):return F.linear(x,w[k+'.weight'],w[k+'.bias'].bfloat16())
    p='bert.embeddings.'
    x=norm(w[p+'word_embeddings.weight'][ids]+w[p+'position_embeddings.weight'][:m]+w[p+'token_type_embeddings.weight'][types],p+'LayerNorm')
    mask=(ids!=0)[:,None,None,:]
    for i in range(self.cfg['num_hidden_layers']):
        k=f'bert.encoder.layer.{i}.'
        q,b,v=[lin(x,k+'attention.self.'+j).reshape(n,m,h,-1).transpose(1,2) for j in ('query','key','value')]
        a=F.scaled_dot_product_attention(q,b,v,attn_mask=mask).transpose(1,2).reshape(n,m,-1)
        x=norm(x+lin(a,k+'attention.output.dense'),k+'attention.output.LayerNorm')
        x=norm(x+lin(F.gelu(lin(x,k+'intermediate.dense')),k+'output.dense'),k+'output.LayerNorm')
    return lin(x,'qa_outputs' if self.qa else 'classifier').float()
 def encode(self,q,docs):
    Q=self.t.encode(q).ids if self.qa else []
    prefix=[self.cls]+Q+([self.sep] if self.qa else [])
    buf=[];meta=[]
    for j,d in enumerate(docs):
        s=self.t.encode(d).ids
        for st in range(0,len(s),511-len(prefix)):
            sub=s[st:st+511-len(prefix)];buf.append(prefix+sub+[self.sep]);meta.append((j,sub))
    out=[[] for d in docs]
    ix=sorted(range(len(buf)),key=lambda i:len(buf[i]))
    for g in range(0,len(ix),8):
        batch=ix[g:g+8];m=max(len(buf[i]) for i in batch)
        ids=torch.tensor([buf[i]+[0]*(m-len(buf[i])) for i in batch]);types=torch.zeros_like(ids)
        if self.qa:types[:,len(prefix):]=1
        z=self.forward(ids,types)
        for i,u in zip(batch,z):
            j,sub=meta[i];a=u[len(prefix):len(prefix)+len(sub)]
            if self.qa:
                # Best contiguous span up to 16 pieces compared with the null span
                S=a[:,0,None]+a[:,1];S.triu_();S=torch.tril(S,15)
                rng=torch.arange(len(sub));m=rng[None,:]-rng[:,None];S[(m<0)|(m>15)]=-torch.inf
                l,r=divmod(int(S.argmax()),len(sub))
                ans=' '.join(self.v[x] for x in sub[l:r+1]).replace(' ##','')
                out[j].append((float(S[l,r]-u[0].sum()),ans))
            else:out[j].extend(a.softmax(1)[:,1].tolist())
    return [max(o) if self.qa else sum(o)/max(1,len(o)) for o in out]
if __name__=='__main__':
 b=Bert('deepset');print(b.encode('What is the capital of France?',['The capital of France is Paris.','Madrid is the capital of Spain.']))
