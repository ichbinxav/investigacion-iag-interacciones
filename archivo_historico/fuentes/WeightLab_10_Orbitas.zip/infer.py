"""Portable CPU reference for next-token probabilities or greedy continuation."""
import sys,os,time,json,hashlib,resource
from pathlib import Path
import numpy as np
from vocab import out,D,V,e8,read_emb
from replay import norm,baseweights,replay_block
import patch
def verify():
 meta=json.load(open('manifest.json'))
 for name,(n,h) in meta['files'].items():
  p=out/name
  assert p.stat().st_size==n and hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==h,name
 print(len(meta['files']),'files verified',flush=True)
def matrix_input(tokens,policy,tw,cfg):
 x=read_emb(np.array(tokens),False)
 branch='acc' if policy in ('patch','direct','tempered') else policy
 for i in range(28):
  x=replay_block(x.reshape(-1,D),i,tw,cfg,len(tokens),[branch])
 return norm(x[0],tw['model.norm.weight'],1e-6)
def logits(x,policy):
 temper=policy=='tempered'
 if temper:policy='patch'
 p=patch.load(out/('output.npz' if policy=='patch' else 'direct.npz')) if policy in ('patch','direct') else None
 for k in range(19):
  s=k*8192
  q=e8.recover((out/f'H{k}.e8').read_bytes(),(min(V-s,8192),D))
  z=x@q.T
  if p is not None:z+=patch.apply(x,p,slice(s,s+len(q)))
  if temper:z*=np.fromfile('beta.f32','<f4')[0]
  yield z
def next_logits(tokens,policy='acc'):
 tw,cfg=baseweights()
 x=matrix_input(tokens,policy,tw,cfg)
 return np.concatenate(list(logits(x[-1:],policy)),axis=1)[0]
def sample(policy):
 from scipy.special import logsumexp
 tok=np.load('test7.npy')[0]
 tw,cfg=baseweights()
 a=matrix_input(tok[:-1],policy,tw,cfg)
 z=np.column_stack(list(logits(a,policy)))
 loss=logsumexp(z,axis=1)-z[np.arange(len(z)),tok[1:]]
 r=np.load('score_main.npz')
 if policy=='tempered':
  bl=np.load('beta_scores.npz')['nll'][1,:128]
  print('128 positions',policy,'avg NLL',float(loss.mean()),'max difference',np.abs(loss-bl).max())
  return
 i=r['names'].tolist().index(policy)
 print('128 positions',policy,'avg NLL',float(loss.mean()),'max difference',np.abs(loss-r['loss'][i,:128]).max(),'prediction mismatch',np.mean(z.argmax(1)!=r['pred'][i,:128]),flush=True)
if __name__=='__main__':
 import argparse
 q=argparse.ArgumentParser()
 q.add_argument('--verify',action='store_true');q.add_argument('--sample',action='store_true')
 q.add_argument('--policy',choices=['acc','none','local','patch','direct','tempered'],default='acc')
 q.add_argument('--prompt');q.add_argument('--steps',type=int,default=1)
 args=q.parse_args()
 if args.verify:verify()
 if args.sample:sample(args.policy)
 if args.prompt:
  from tokenizers import Tokenizer
  tok=Tokenizer.from_file(str(out/'tokenizer.json'))
  ids=tok.encode(args.prompt,add_special_tokens=False).ids
  start=time.monotonic();generated=[]
  for step in range(args.steps):
   scores=next_logits(ids,args.policy)
   idx=int(np.argmax(scores))
   ids.append(idx);generated.append(idx)
   print(step,idx,repr(tok.decode(generated,skip_special_tokens=False)),round(time.monotonic()-start,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
   if idx in [151643,151645]:break
