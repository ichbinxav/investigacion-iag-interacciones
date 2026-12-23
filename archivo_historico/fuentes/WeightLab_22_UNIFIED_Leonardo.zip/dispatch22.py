import json,sys,os,subprocess
from pathlib import Path
stage=sys.argv[1];i=int(sys.argv[2]);root=Path(os.environ['WL_OUT']);data=os.environ['WL_DATA'];rows=json.load(open(('dev' if stage=='test' else stage)+'.json'))
if stage=='test':
 selected=[]
 for family in sorted({r['family'] for r in rows}):
  rr=[r for r in rows if r['family']==family];done=[]
  for r in rr:
   p=root/'dev'/family/r['tag']/'result.json'
   if p.is_file():
    z=json.load(open(p));done.append((z['dev_ppl'],r))
  for b in [3.5,3.25,3,2.75,2.5]:selected.extend([r for _,r in sorted([x for x in done if x[1]['bits']==b and not x[1]['reference']],key=lambda x:x[0])[:2]])
  selected.extend([r for _,r in sorted([x for x in done if x[1]['tag'].startswith('control')],key=lambda x:x[0])[:3]])
  selected.extend([r for _,r in done if r['reference']])
 rows=selected
if i>=len(rows):sys.exit(0)
r=rows[i];d=root/stage/r['family']/r['tag'];d.mkdir(parents=True,exist_ok=True)
if (d/'result.json').is_file():print('already complete',d);sys.exit(0)
cmd=[sys.executable,'run_model.py','--model',r['model'],'--data',data,'--out',str(d),'--bits',str(r['bits']),'--mask',str(r['mask']),'--stage',stage]
if r['reference']:cmd.append('--reference')
# Test on an untouched split; packing optional, exact records are accounted even without writing all payloads.
if stage=='test' and not r['reference'] and os.environ.get('WL_PACK','0')=='1':cmd.append('--pack')
print(r,flush=True);subprocess.run(cmd,check=True)
