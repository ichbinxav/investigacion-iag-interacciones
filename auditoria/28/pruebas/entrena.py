# Modelo mini de letras (Qwen2 aleatorio, 6 bloques) para ejercitar run_model.py de principio a fin en CPU.
import json,sys,time,torch,numpy as np
from pathlib import Path
from transformers import Qwen2Config,Qwen2ForCausalLM
T=Path(__file__).parent;D=Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/data')
torch.manual_seed(int(sys.argv[2]) if len(sys.argv)>2 else 0);torch.set_num_threads(1);lim=float(sys.argv[1]);seed=int(sys.argv[2]) if len(sys.argv)>2 else 0
ck=T/f'mini/ck{seed}.pt';out=T/f'mini/m{seed}'
if not (T/'mini/data/cal.jsonl').exists():
 L=[json.loads(l)['text'] for l in open(D/'cal.jsonl')];s='\n\n'.join(L).encode()
 (T/'mini/train.bin').write_bytes(s[400000:6400000])
 def esc(n,b):(T/f'mini/data/{n}.jsonl').write_text(json.dumps({'text':b.decode('latin1')})+'\n')
 esc('cal',s[:200000])
 for n in('dev','test'):esc(n,'\n\n'.join(json.loads(l)['text'] for l in open(D/(n+'.jsonl'))).encode()[:300000])
c=Qwen2Config(vocab_size=256,hidden_size=128,intermediate_size=384,num_hidden_layers=6,num_attention_heads=4,num_key_value_heads=4,max_position_embeddings=512,tie_word_embeddings=False,use_cache=False)
m=Qwen2ForCausalLM(c);o=torch.optim.AdamW(m.parameters(),lr=2e-3,weight_decay=.01);st=0
if ck.exists():z=torch.load(ck);m.load_state_dict(z['m']);o.load_state_dict(z['o']);st=z['st']
x=np.frombuffer((T/'mini/train.bin').read_bytes(),'u1');r=np.random.default_rng(1000*seed+st);t=time.time();TOT=500;ls=[]
while time.time()-t<lim and st<TOT:
 i=r.integers(0,len(x)-129,16);b=torch.tensor(np.stack([x[j:j+129] for j in i]).astype('i8'))
 for g in o.param_groups:g['lr']=2e-3*min(1,(st+1)/50)*(0.05+0.95*(1-st/TOT))
 l=torch.nn.functional.cross_entropy(m(b[:,:-1]).logits.reshape(-1,256),b[:,1:].reshape(-1));o.zero_grad();l.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),1.);o.step();st+=1;ls.append(float(l))
torch.save({'m':m.state_dict(),'o':o.state_dict(),'st':st},ck);print(st,np.mean(ls[-20:]) if ls else None,round(time.time()-t,1))
if st>=TOT:m.to(torch.bfloat16).save_pretrained(out);print('guardado',out)
