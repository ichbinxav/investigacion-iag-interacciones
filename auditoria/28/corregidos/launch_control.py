"""Explicit WeightLab stages with immutable plans and a shared resource gate."""
import argparse,hashlib,json,math,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
GATE=ROOT.parent/'Leonardo_Jobs'/'resource_gate.py'
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text())
def freeze(path,obj):
 text=json.dumps(obj,sort_keys=True,indent=2)+'\n'
 if path.exists() and path.read_text()!=text:raise ValueError('Immutable file changed; choose NEW run directory: '+str(path))
 if not path.exists():path.write_text(text)
def results(stage,plans,out):
 complete=[]
 for row in read(plans/(stage+'.json')):
  folder=out/stage/row['family']/row['tag'];r=read(folder/'result.json');c=read(folder/'completion.json')
  if c.get('result_sha256')!=sha(folder/'result.json') or c.get('identity',{}).get('plan_sha256')!=sha(plans/(stage+'.json')):raise ValueError('Trial completeness/fingerprint mismatch')
  for field in ('ppl','raw_ppl','dev_ppl'):
   if not isinstance(r.get(field),(int,float)) or not math.isfinite(r[field]) or r[field]<1:raise ValueError('Invalid perplexity: '+str(folder))
  if not r.get('raw_window_nll') or not all(math.isfinite(x) for x in r['raw_window_nll']):raise ValueError('Missing finite individual NLL')
  if not row['reference'] and (r.get('effective_bits') is None or r['effective_bits']>row['bits']+1e-10):raise ValueError('Bit budget failed')
  complete.append((row,r))
 return complete
def require_pilot(plans,out,ratio):
 rows=results('pilot',plans,out);base={r['family']:z for r,z in rows if r['reference']}
 for r,z in rows:
  b=base[r['family']]
  if z['dev_sha256']!=b['dev_sha256']:raise ValueError('Pilot token inputs differ')
  if not r['reference'] and z['raw_ppl']/b['raw_ppl']>ratio:raise ValueError('Pilot exceeds conservative PPL-ratio engineering gate')
def make_test(plans,out):
 rows=results('dev',plans,out);selected=[]
 for family in sorted({r['family'] for r,z in rows}):
  done=[(r,z) for r,z in rows if r['family']==family]
  for bits in [3.5,3.25,3,2.75,2.5]:selected.extend(r for r,z in sorted([(r,z) for r,z in done if r['bits']==bits and not r['reference']],key=lambda p:p[1]['dev_ppl'])[:2])
  selected.extend(r for r,z in sorted([(r,z) for r,z in done if r['tag'].startswith('control')],key=lambda p:p[1]['dev_ppl'])[:3])
  selected.extend(r for r,z in done if r['reference'])
 freeze(plans/'test.json',selected)
def complete_rows(stage,plans,out):
 h=sha(plans/(stage+'.json'));good=[]
 for row in read(plans/(stage+'.json')):
  folder=out/stage/row['family']/row['tag']
  try:
   c=read(folder/'completion.json');ok=c.get('result_sha256')==sha(folder/'result.json') and c.get('identity',{}).get('plan_sha256')==h
  except (OSError,ValueError):ok=False
  if ok:good.append(row)
 return good
def make_retry(stage,plans,out,k):
 prev=stage if k==1 else f'{stage}.r{k-1}'
 if read(plans/(prev+'.slurm.json')).get('state')!='released':raise ValueError('Reconcile the previous attempt before retrying')
 good=complete_rows(stage,plans,out);miss=[r for r in read(plans/(stage+'.json')) if r not in good]
 if not miss:raise ValueError('Nothing to retry')
 name=f'{stage}.r{k}';freeze(plans/(name+'.json'),miss);return name
def parent_id(stage,plans,submit):
 # Con reintentos, cada fila de la etapa anterior debe constar COMPLETED/0:0 en alguno de sus envios.
 if stage=='pilot':return None
 previous='pilot' if stage=='dev' else 'dev'
 if not (plans/(previous+'.r1.slurm.json')).exists():return parent_simple(stage,plans,submit)
 done=[];names=[previous];k=1
 while (plans/f'{previous}.r{k}.slurm.json').exists():names.append(f'{previous}.r{k}');k+=1
 for n in names:
  receipt=read(plans/(n+'.slurm.json'));jid=str(receipt.get('slurm_job_id',''))
  if receipt.get('state') not in ('submitted','released') or not jid.isdigit():raise ValueError('Verified parent Slurm receipt missing')
  if receipt.get('campaign')!='WeightLab' or receipt.get('stage')!=n or receipt.get('export',{}).get('WL_PLAN_DIR')!=str(plans):raise ValueError('Parent receipt belongs to different campaign')
  if submit:
   r=subprocess.run(['sacct','-n','-P','-j',jid,'--format=JobID%64,State,ExitCode'],capture_output=True,text=True,check=True,timeout=60);rows=read(plans/(n+'.json'))
   for line in r.stdout.splitlines():
    p=line.strip().split('|')
    if len(p)>=3 and p[1]=='COMPLETED' and p[2]=='0:0' and p[0].startswith(jid+'_') and p[0].split('_')[1].isdigit():done.append(rows[int(p[0].split('_')[1])])
 if submit and any(r not in done for r in read(plans/(previous+'.json'))):raise ValueError('Incomplete parent scheduler evidence')
 return jid
def parent_simple(stage,plans,submit):
 if stage=='pilot':return None
 previous='pilot' if stage=='dev' else 'dev';receipt=read(plans/(previous+'.slurm.json'));jid=str(receipt.get('slurm_job_id',''))
 if receipt.get('state') not in ('submitted','released') or not jid.isdigit():raise ValueError('Verified parent Slurm receipt missing')
 if receipt.get('campaign')!='WeightLab' or receipt.get('stage')!=previous or receipt.get('export',{}).get('WL_PLAN_DIR')!=str(plans):raise ValueError('Parent receipt belongs to different campaign')
 if submit:
  r=subprocess.run(['sacct','-n','-P','-j',jid,'--format=JobID%64,State,ExitCode'],capture_output=True,text=True,check=True,timeout=60)
  expected={jid+'_'+str(i) for i in range(len(read(plans/(previous+'.json'))))};done=set()
  for line in r.stdout.splitlines():
   p=line.strip().split('|')
   if p[0] in expected:
    if len(p)<3 or p[1]!='COMPLETED' or p[2]!='0:0':raise ValueError('Parent has failed or unfinished tasks')
    done.add(p[0])
  if done!=expected:raise ValueError('Incomplete parent scheduler evidence')
 return jid
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('stage',choices=['pilot','dev','test']);p.add_argument('--submit',action='store_true');p.add_argument('--preflight');p.add_argument('--max-gpu-hours',type=float,required=True);p.add_argument('--parallel',type=int,default=8);p.add_argument('--max-pilot-ppl-ratio',type=float,default=1.5);p.add_argument('--retry',type=int,default=0,help='1, 2...: envia solo las tareas sin resultado verificado');a=p.parse_args()
 if not GATE.is_file():raise ValueError('Shared resource gate missing')
 required=['WL_ACCOUNT','WL_MODELS','WL_DATA','WL_OUT','WL_PYTHON','AI_GLOBAL_LEDGER']
 if any(not os.environ.get(k) for k in required):raise ValueError('Required environment: '+','.join(required))
 out=Path(os.environ['WL_OUT']).resolve();data=Path(os.environ['WL_DATA']).resolve();models=Path(os.environ['WL_MODELS']).resolve();plans=out/'plans'
 if out in (data,models,ROOT):raise ValueError('Output must be independent from code/data/models')
 marker=out/'campaign_identity.json'
 if out.exists() and any(out.iterdir()) and not marker.exists():raise ValueError('Output directory contains unrelated data; choose a fresh directory')
 out.mkdir(parents=True,exist_ok=True);plans.mkdir(exist_ok=True)
 identity={'campaign':'WeightLab','source_sha256':{f.name:sha(f) for f in ROOT.iterdir() if f.suffix in ('.py','.sh','.cpp')},'data_root':str(data),'model_root':str(models)}
 freeze(marker,identity)
 for split in ('cal','dev','test'):
  if not (data/(split+'.jsonl')).is_file():raise ValueError('Missing prepared dataset split: '+split)
 env=dict(os.environ,WL_PLAN_DIR=str(plans));subprocess.run([sys.executable,str(ROOT/'plan22.py')],env=env,cwd=ROOT,check=True)
 if a.stage!='pilot':require_pilot(plans,out,a.max_pilot_ppl_ratio)
 if a.stage=='test':make_test(plans,out)
 jid=parent_id(a.stage,plans,a.submit);name=make_retry(a.stage,plans,out,a.retry) if a.retry else a.stage;rows=read(plans/(name+'.json'));minutes=90 if a.stage=='pilot' else 360
 exports={k:env[k] for k in ['WL_MODELS','WL_DATA','WL_OUT','WL_PYTHON','WL_PLAN_DIR']};exports.update(WL_MODELS=str(models),WL_DATA=str(data),WL_OUT=str(out),WL_STAGE=a.stage,WL_MANIFEST=name,WL_PACK=env.get('WL_PACK','1' if a.stage=='test' else '0'))
 plan={'schema_version':1,'campaign':'WeightLab','stage':name,'account':env['WL_ACCOUNT'],'partition':env.get('WL_PARTITION','boost_usr_prod'),'tasks':len(rows),'parallel':a.parallel,'gpus_per_task':1,'cpus_per_task':8,'mem_per_task_mb':120000,'wall_minutes':minutes,'max_gpu_hours':a.max_gpu_hours,'script':str(ROOT/'job22.sh'),'workdir':str(ROOT),'export':exports,'manifest_sha256':sha(plans/(name+'.json'))}
 plan['storage_root']=str(out);plan['expected_storage_bytes']=1024**3
 if a.stage=='test' and exports['WL_PACK']=='1':
  for row in rows:
   if not row['reference']:
    weightbytes=sum(f.stat().st_size for f in Path(row['model']).iterdir() if f.is_file() and (f.suffix=='.safetensors' or f.name.startswith('pytorch_model') and f.suffix=='.bin'))
    plan['expected_storage_bytes']+=int(weightbytes*row['bits']/16*1.1)
 if jid:plan['dependency']='afterok:'+jid
 planfile=plans/(name+'.submission.json');freeze(planfile,plan)
 command=[sys.executable,str(GATE),'--plan',str(planfile)]
 if a.submit:
  if not a.preflight:raise ValueError('Fresh remote authorization/quota preflight required')
  # Environment checks import libraries only; no model is loaded on login.
  subprocess.run([env['WL_PYTHON'],'-c','import torch,transformers,accelerate,safetensors,numpy,scipy;assert torch.version.cuda'],check=True)
  subprocess.run(['g++','-std=c++17','-O3','-march=x86-64','-fopenmp','-fPIC','-shared','codec.cpp','-o','libwl22.so.new'],cwd=ROOT,check=True);os.replace(ROOT/'libwl22.so.new',ROOT/'libwl22.so')
  command+=['--submit','--preflight',a.preflight,'--ledger',env['AI_GLOBAL_LEDGER'],'--receipt',str(plans/(name+'.slurm.json'))]
 subprocess.run(command,check=True)
if __name__=='__main__':
 try:main()
 except (ValueError,OSError,KeyError,subprocess.SubprocessError) as exc:print(json.dumps({'status':'blocked','error':str(exc)}),file=sys.stderr);sys.exit(2)
