import os,json,time
from pcore import Pythia,np,objective,trim
from globalfit import produce,select,evaluate_many
from model import Model
def main():
 t=time.time();s=Pythia(1000,'mix');p=Pythia(1000,'ref')
 # Use teacher states from W8 for the exact calibration windows, teacher head rows read from ref and aligned.
 z=np.load('1000_mix_states128.npz');ids=z['ids'];cal=ids[:8];dev=ids[12:16];hp=z['hp'][:cal.shape[0]*64].reshape(cal.shape[0],64,s.d)
 # teacher rows in original vocab ordering; remap to student internal order
 teacher=np.empty((s.V,s.d),'f2')
 for i,w in p.head():teacher[s.mapping[i:i+len(w)]]=w.astype('f2')
 prior=np.load('1000_mix_layer128.npz')
 print('parameters',s.n,'bytes',s.size,'strict repair budget',s.n*5//16-s.size,flush=True)
 variants=produce(s,cal,teacher,hp,prior)
 del teacher,hp;trim()
 # All variants verified at <=2.5, choose on development. Preserve the alternatives.
 best,c,size,dr=select(s,variants,dev,'1b_selected')
 # held-out 16 windows from prior blind corpus not used on 1B in WL8; no use in selection
 test=np.load('blind.npy')[1::4,:65];np.savez('1b_split.npz',cal=cal,dev=dev,test=test)
 print('--- TEST ---',len(test)*64,flush=True)
 # compare baseline and selected; retain full matched teacher
 tr=evaluate_many(s,test,[('base',None,0.),('selected',c,1.)],2)
 tr.update(evaluate_many(p,test,[('ref',None,0.)],1))
 # rate-matched control: use extra bytes for early/late matrices (same policy as W8)
 cap=s.size+size;selected=set()
 def cost():return s.size+sum(sum(e[3] for e in p.m.idx[k])-sum(e[3] for e in s.m.idx[k]) for k in selected)+65536
 if size>65536:
  for l in [0,s.L-1,1,s.L-2,2,s.L-3]:
   for k,v in s.m.idx.items():
    if f'layers.{l}.' in k and len(v[0][1])==2:
     selected.add(k)
     if cost()>cap:selected.remove(k)
  original=s.m.stream
  def stream(k):yield from (p.m if k in selected else base_model).stream(k)
  # keep original bound stream for non-replaced matrices without recursion
  def mixed(k):yield from (p.m.stream(k) if k in selected else original(k))
  s.m.stream=mixed
  control=evaluate_many(s,test,[('control',None,0.)],1)
  s.m.stream=original;tr.update(control)
 out=dict(params=s.n,basebytes=s.size,refbytes=p.size,correctionbytes=size,selected=best,variant_sizes={k:v[2] for k,v in variants.items()},dev=dr,test=tr,control_keys=sorted(selected),controlbytes=(cost() if selected else s.size),seconds=time.time()-t)
 json.dump(out,open('1b_result.json','w'));print('done',time.time()-t,flush=True)
if __name__=='__main__':main()
