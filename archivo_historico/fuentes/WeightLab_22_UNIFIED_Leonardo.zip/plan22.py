import json,sys,itertools,os
from pathlib import Path
root=Path(os.environ['WL_MODELS']);result=Path(os.environ['WL_OUT']);models=[]
for base,controls in [('Qwen2.5-7B-Instruct',['Qwen2.5-7B-Instruct-AWQ','Qwen2.5-7B-Instruct-GPTQ-Int4']),('Mistral-7B-Instruct-v0.3',['Mistral-7B-Instruct-v0.3-AWQ','Mistral-7B-Instruct-v0.3-GPTQ']),('Qwen2.5-14B-Instruct',['Qwen2.5-14B-Instruct-AWQ','Qwen2.5-14B-Instruct-GPTQ-Int4'])]:
 if (root/base/'config.json').is_file():models.append((base,[c for c in controls if (root/c/'config.json').is_file()]))
assert models,'No staged models found';rates=[3.5,3.25,3,2.75,2.5];rows=[];pilot=[]
def row(base,path,b,mask,ref,tag):return {'family':base,'model':str(root/path),'bits':b,'mask':mask,'reference':ref,'tag':tag}
for base,controls in models:
 pilot.append(row(base,base,3.5,31,False,'pilot'))
 for b,k in itertools.product(rates,range(32)):rows.append(row(base,base,b,k,False,f'b{b:g}-m{k:02d}'))
 # Strong matched 4.0-effective and 4.125 nominal-plus-overhead domestic controls.
 for b in [4.0,4.25]:
  for k in [0,15,31]:rows.append(row(base,base,b,k,False,f'control{b:g}-m{k:02d}'))
 rows.append(row(base,base,16,0,True,'BF16'))
 for c in controls:rows.append(row(base,c,4,0,True,c))
for name,arr in [('pilot',pilot),('dev',rows)]:Path(name+'.json').write_text(json.dumps(arr,indent=2))
print(json.dumps({'models':models,'pilot':len(pilot),'dev':len(rows),'max_test':len(models)*19}))
