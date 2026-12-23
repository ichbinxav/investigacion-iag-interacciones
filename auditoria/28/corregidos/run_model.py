"""Full-model research screen: dequantized inference, NOT a packed serving benchmark."""
import argparse,json,math,os,struct,time,hashlib,copy
from pathlib import Path
import numpy as np
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
from codec import encode,decode
p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--data',required=True);p.add_argument('--out',required=True);p.add_argument('--bits',type=float,default=3.5);p.add_argument('--mask',type=int,default=31);p.add_argument('--stage',choices=['pilot','dev','test'],default='dev');p.add_argument('--reference',action='store_true');p.add_argument('--pack',action='store_true');p.add_argument('--seed',type=int,default=22);a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
assert torch.cuda.is_available();torch.manual_seed(a.seed);torch.set_grad_enabled(False);torch.backends.cuda.matmul.allow_tf32=False
modelpath=Path(a.model);tok=AutoTokenizer.from_pretrained(a.model,local_files_only=True,trust_remote_code=False);m=AutoModelForCausalLM.from_pretrained(a.model,local_files_only=True,trust_remote_code=False,torch_dtype=torch.bfloat16,device_map={'':'cuda:0'}).eval();m.config.use_cache=False
N=sum(v.numel() for v in m.parameters());assert N>0
# IDs are split before scoring; digest records exact inputs. No test read during screening.
def data(split,n,L):
 f=Path(a.data)/(split+'.jsonl');assert f.is_file(),f
 texts=[json.loads(s)['text'] for s in f.open() if s.strip()];assert texts
 ids=tok('\n\n'.join(texts),add_special_tokens=False,return_attention_mask=False)['input_ids'];assert len(ids)>=n*(L+1),(split,len(ids),n,L)
 ids=np.array(ids[:n*(L+1)],dtype=np.int64).reshape(n,L+1);return torch.tensor(ids,device='cuda'),hashlib.sha256(ids.tobytes()).hexdigest()
L=128 if a.stage=='pilot' else 256;cal,ch=data('cal',2 if a.stage=='pilot' else 12,128);dev,dh=data('dev',2 if a.stage=='pilot' else 24,L)
# External test used only by selected runs, never used to choose variants.
test,th=(data('test',128,256) if a.stage=='test' else (dev,dh))
flags={name:bool(a.mask&(1<<i)) for i,name in enumerate(['trellis','diag','sensitivity','protect','residual'])}
params=dict(m.named_parameters());mods=dict(m.named_modules());eligible={n:v for n,v in params.items() if v.ndim==2 and v.shape[1]%128==0 and v.dtype==torch.bfloat16};
# Protect first blocks/vocabulary via higher priority, not an uncosted precision exception.
# Collect covariance diagonal on original activations; optionally squared backprop output gradients.
stat={};grad={};recoge=True;emb_g=None;handles=[];current={};pc={};counter={}
for n,w in eligible.items():
 name=n.rsplit('.',1)[0];mod=mods.get(name)
 if not isinstance(mod,torch.nn.Linear):continue
 def hook(mod,inputs,output,n=n):
  x=inputs[0].detach().reshape(-1,inputs[0].shape[-1]).float()
  if recoge:stat[n]=stat.get(n,0)+x.square().sum(0).cpu();counter[n]=counter.get(n,0)+len(x)
  if recoge and flags['residual'] and ('down_proj' in n or 'o_proj' in n):
   take=x[:min(32,len(x))].half().cpu();pc.setdefault(n,[]).append(take)
  if flags['sensitivity'] and output.requires_grad:
   def bh(g,n=n):
    z=g.detach().reshape(-1,g.shape[-1]).float();grad[n]=grad.get(n,0)+z.square().sum(0).cpu()
   output.register_hook(bh)
 handles.append(mod.register_forward_hook(hook))
if not a.reference:
 if flags['sensitivity']:
  # Freeze parameters, take gradient of predictive loss through activations only.
  m.requires_grad_(False);recoge=False
  for ids in cal[:min(4,len(cal))]:
   with torch.enable_grad():
    emb=m.get_input_embeddings()(ids[None,:-1]).detach().requires_grad_(True);z=m(inputs_embeds=emb,use_cache=False).logits.float();loss=torch.nn.functional.cross_entropy(z.reshape(-1,z.shape[-1]),ids[1:]);loss.backward();gz=emb.grad.detach().reshape(-1,emb.shape[-1]).float().square().sum(0).cpu();emb_g=gz if emb_g is None else emb_g+gz
  recoge=True
 for ids in cal:
  m(ids[None,:-1],use_cache=False)
 for h in handles:h.remove()
else:
 for h in handles:h.remove()
# Exact bytes for a research payload container: per-record 4-byte name length, name, 8-byte payload length.
# Common tokenizer/config files counted verbatim; decoder excluded consistently for local controls.
packf=(out/'model.wl22').open('wb') if a.pack and not a.reference else None
written=0;record_index=[]
def emit(name,blob):
 global written
 name=name.encode();header=struct.pack('<I',len(name))+name+struct.pack('<Q',len(blob));record_index.append((name.decode(),written,len(blob)));written+=len(header)+len(blob)
 if packf:packf.write(header);packf.write(blob)
def overhead(name):return 12+len(name.encode())
emb_name=next((n for n,v in params.items() if v is m.get_input_embeddings().weight),None);emb_n=np.bincount(cal[:,:-1].cpu().numpy().ravel(),minlength=params[emb_name].shape[0]).astype(float)
alloc=[];fixed=0;scales={};ranks={};TILE=128;meta_names=[]
# Plan with real 128-weight groups, FP16 scale per group and tile assignment metadata.
if not a.reference:
 for f in modelpath.iterdir():
  if f.is_file() and (f.suffix in ('.json','.txt','.model','.tiktoken') or f.name.startswith('LICENSE')) and not f.name.endswith('.index.json'):
   emit('asset:'+f.name,f.read_bytes())
 emit('format',json.dumps({'format':'WL22-1','mask':a.mask,'group':128,'tile':TILE,'seed':19,'model':str(modelpath.name)},sort_keys=True).encode())
 for n,w in params.items():
  if n not in eligible:
   emit('raw:'+n,w.detach().contiguous().view(torch.uint8).cpu().numpy().tobytes());continue
  rows,cols=w.shape;g=cols//128;statn=stat.get(n)
  sc=np.ones(cols,dtype='f') if statn is None else np.sqrt(statn.numpy()/max(1,counter[n])+1e-12);sc/=max(float(np.median(sc)),1e-8)
  sc=np.clip(sc,.25,4).astype('f2').astype('f') if flags['diag'] else np.ones(cols,dtype='f')
  scales[n]=sc
  if flags['diag']:emit('scale:'+n,sc.astype('<f2').tobytes())
  rk=4 if flags['residual'] and n in pc else 0;ranks[n]=rk
  if rk:fixed+=overhead('residual:'+n)+2*rk*(rows+cols)
  # Scores estimate group error benefit from activation energy and diagonal gradient energy, measured on calibration.
  # Raw importance not a claim of exact Hessian/optimal bit placement.
  for i in range(0,rows,TILE):
   R=min(TILE,rows-i);x=w[i:i+R].float().cpu().numpy();energy=float(np.mean((x*sc)**2));
   if flags['sensitivity'] and n in grad:
    # Antes: media de la tesela / media del tensor, y sc dividido por la mediana del tensor. Eso borra la diferencia entre tensores.
    energy=float(np.mean(x*x*(statn.numpy()/max(1,counter[n]))))*float(np.mean(grad[n].numpy()[i:i+R]))
   elif flags['sensitivity'] and n==emb_name:
    # Tabla de entrada: la fila i actua con la frecuencia del token i y el gradiente de su columna.
    fr=(emb_n[i:i+R]+.5)/(emb_n.sum()+.5*rows);energy=float(np.mean((x*x)*fr[:,None]*emb_g.numpy()))
   if flags['protect'] and ('embed_tokens' in n or 'lm_head' in n or any(f'layers.{k}.' in n for k in range(4))):energy*=4
   key=f'weight:{n}:{i}';ng=R*g;fixed+=overhead(key)+1+ng*2;alloc.append([n,i,R,ng,energy,2])
 # 2-bit minimum; allocate incremental 3/4-bit raises at equal bytes/weight with a decreasing marginal proxy.
 budget=int(a.bits*N/8);minimum=written+fixed+sum(t[3]*32 for t in alloc);remaining=budget-minimum
 if remaining<0:raise RuntimeError(f'minimum {minimum*8/N:.6f} exceeds budget {a.bits}')
 options=sorted([(t[4]*k,i,b) for i,t in enumerate(alloc) for b,k in [(3,1.),(4,.25)]],reverse=True)
 # If sensitivity off, uniform allocation priority is deterministic by tile; energy still supports useful baseline rate allocation.
 for _,i,b in options:
  t=alloc[i];cost=t[3]*16
  if t[5]==b-1 and cost<=remaining:t[5]=b;remaining-=cost
 plan={}
 for n,i,R,ng,e,b in alloc:plan.setdefault(n,[]).append((i,R,b))
 for n,w in eligible.items():
  sc=scales[n];rk=ranks[n];orig=w.detach().float().cpu().numpy() if rk else None
  for i,R,b in plan[n]:
   x=w[i:i+R].float().cpu().numpy();z,buf=encode(np.ascontiguousarray(x*sc),b,flags['trellis'],3);assert buf.nbytes==R*(w.shape[1]//128)*(16*b+2);emit(f'weight:{n}:{i}',bytes([b])+buf.tobytes());w[i:i+R].copy_(torch.from_numpy(z/sc).to(device=w.device,dtype=w.dtype))
  if rk:
   # Low-rank least-squares residual on teacher activation subspace; add for numerical quality, account factors.
   X=torch.cat(pc[n],dim=0).float().cuda();_,_,vh=torch.linalg.svd(X,full_matrices=False);V=vh[:rk].T.contiguous();err=torch.from_numpy(orig).to('cuda')-w.float();U=(err@V).half();V=V.T.contiguous().half();emit('residual:'+n,U.cpu().numpy().tobytes()+V.cpu().numpy().tobytes());w.copy_((w.float()+U.float()@V.float()).to(w.dtype));del X,V,U,err,orig
 if packf:packf.close();assert (out/'model.wl22').stat().st_size==written
 assert written<=budget,(written,budget);(out/'records.json').write_text(json.dumps(record_index));
# Full-vocabulary next-token loss; no label filtering. Temperature selected only on dev for all candidates/controls.
def eval_ids(xs,temps):
 rows=[];acc=[];torch.cuda.synchronize();start=time.monotonic()
 for ids in xs:
  logits=m(ids[None,:-1],use_cache=False).logits[0].float();labels=ids[1:];rows.append([float(torch.nn.functional.cross_entropy(logits*t,labels)) for t in temps]);acc.append(float((logits.argmax(-1)==labels).float().mean()))
 torch.cuda.synchronize();return np.array(rows),acc,time.monotonic()-start
Ts=[.85,.9,.95,1.,1.05,1.1,1.15];dv,_,_=eval_ids(dev,Ts);idx=int(dv.mean(0).argmin());v,acc,sec=eval_ids(test,[Ts[idx],1.]);
res={'model':str(a.model),'mask':a.mask,'flags':flags,'target_bits':a.bits,'stage':a.stage,'parameters':N,'payload_bytes':None if a.reference else written,'effective_bits':None if a.reference else written*8/N,'temperature':Ts[idx],'ppl':float(np.exp(v[:,0].mean())),'raw_ppl':float(np.exp(v[:,1].mean())),'window_nll':v[:,0].tolist(),'raw_window_nll':v[:,1].tolist(),'accuracy':float(np.mean(acc)),'dev_ppl':float(np.exp(dv[:,idx].mean())),'cal_sha256':ch,'dev_sha256':dh,'test_sha256':th,'seconds_dequantized':sec,'gpu_peak_bytes':torch.cuda.max_memory_allocated(),'note':'Dequantized BF16 simulation; no packed speed or energy claim.'}
res.update(payload_written=bool(a.pack and not a.reference),representation_status='stored_payload_without_reload_validation' if a.pack and not a.reference else 'computed_payload_bytes_only',scientific_target_eligible=False,full_representation_bits=None,context_length=L,scored_windows=len(test),window_token_count=int(test.shape[1]-1),quantization_seconds_included=False,intra_trial_checkpoint_supported=False)
if a.pack and not a.reference:
 h=hashlib.sha256()
 with (out/'model.wl22').open('rb') as handle:
  for chunk in iter(lambda:handle.read(1024*1024),b''):h.update(chunk)
 res['payload_sha256']=h.hexdigest()
res['limitations']=['No complete packed-model loader or reload equivalence test','Payload size is not full serving footprint','Inference uses reconstructed BF16 weights','No energy measurement','Peak memory includes calibration and quantization','Checkpoint identity currently includes config; original weight revision still requires external manifest']
encoded=json.dumps(res,indent=2,allow_nan=False);temporary=out/'result.json.tmp';temporary.write_text(encoded);temporary.replace(out/'result.json');print(encoded,flush=True)
