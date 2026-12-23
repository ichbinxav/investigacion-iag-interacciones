"""Una tarea de la etapa piloto falla. Se puede seguir? Slurm es FALSO (subprocess.run sustituido): no se contacta con nada.
uso: prueba_reintento.py CARPETA_CON_WeightLab_22_UNIFIED_Y_Leonardo_Jobs"""
import sys,os,json,shutil,tempfile,subprocess,datetime as dt,io,contextlib
from pathlib import Path
from unittest.mock import patch
orig=Path(sys.argv[1]).resolve();tmp=Path(tempfile.mkdtemp(prefix='wl22-reint-')).resolve()
for d in('WeightLab_22_UNIFIED','Leonardo_Jobs'):shutil.copytree(orig/d,tmp/d)
W=tmp/'WeightLab_22_UNIFIED';stub='''import argparse,json,sys
from pathlib import Path
p=argparse.ArgumentParser()
for x in("model","data","out","bits","mask","stage"):p.add_argument("--"+x)
p.add_argument("--reference",action="store_true");p.add_argument("--pack",action="store_true");a=p.parse_args();o=Path(a.out)
open(Path(a.data)/"ejecutadas.txt","a").write(o.name+"\\n")
f=Path(a.data)/"FALLA"
if f.exists() and f.read_text()==o.name:sys.exit(1)
v=3.0
(o/"result.json").write_text(json.dumps(dict(ppl=v,raw_ppl=v,dev_ppl=v,raw_window_nll=[1.0],window_nll=[1.0],effective_bits=None if a.reference else float(a.bits),dev_sha256="x",test_sha256="x")))
''';(W/'run_model.py').write_text(stub)
mo=tmp/'modelos';da=tmp/'datos';out=tmp/'sal';da.mkdir();n='Qwen2.5-7B-Instruct';(mo/n).mkdir(parents=True);(mo/n/'config.json').write_text('{}');(mo/n/'model.safetensors').write_bytes(b'x')
for s in('cal','dev','test'):(da/(s+'.jsonl')).write_text('{"text":"x"}\n')
led=tmp/'libro.json';os.environ.update(WL_ACCOUNT='c',WL_MODELS=str(mo),WL_DATA=str(da),WL_OUT=str(out),WL_PYTHON=sys.executable,AI_GLOBAL_LEDGER=str(led))
sys.path[:0]=[str(W),str(tmp/'Leonardo_Jobs')];import launch_control as L,resource_gate as G
real=subprocess.run;estado={};cont=[100]
def corre(cmd,**k):
 cmd=[str(c) for c in cmd];R=lambda o='',c=0,e='':subprocess.CompletedProcess(cmd,c,o,e)
 if cmd[0]=='g++':(W/'libwl22.so.new').write_bytes(b'x');return R()
 if '-c' in cmd and 'import torch' in cmd[-1]:return R()
 if cmd[0]=='sbatch':
  cont[0]+=1;j=str(cont[0]);env=dict(os.environ);[env.__setitem__(*x.split('=',1)) for x in next(c for c in cmd if c.startswith('--export')).split(',')[1:]]
  N=int(next(c for c in cmd if c.startswith('--array')).split('-')[-1].split('%')[0])+1;L_=[]
  for i in range(N):
   r=real([sys.executable,'dispatch22.py',env['WL_STAGE'],str(i)],cwd=W,env=env,capture_output=True,text=True);L_.append((f'{j}_{i}','COMPLETED|0:0' if r.returncode==0 else 'FAILED|1:0'))
  estado[j]=L_;return R(j+'\n')
 if cmd[0]=='sacct':return R('\n'.join(f'{a}|{b}|gres/gpu=1|60' for a,b in estado[cmd[cmd.index('-j')+1]]))
 if len(cmd)>1 and cmd[1].endswith('resource_gate.py'):
  c=G.main(cmd[2:])
  if c:raise subprocess.CalledProcessError(c,'gate')
  return R()
 return real(cmd,**k)
def pre():
 a=dt.datetime.now(dt.timezone.utc);p=dict(schema_version=1,cluster='Leonardo',verified_at=a.isoformat(),login_host='h',account='c',authorization_verified=True,quota_verified=True,authorized_campaigns=['WeightLab'],authorized_partitions=['boost_usr_prod'],global_ledger_path=str(led),authorization_evidence='s',quota_evidence='s',gpu_hour_conversion_evidence='s',remaining_gpu_hours=1e5,allocation_expires_at=(a+dt.timedelta(days=9)).isoformat(),active_jobs=[],active_jobs_complete=True,storage_verified=True,storage_path=str(out),storage_free_bytes=10**15,limits=dict(max_concurrent_gpus=8,max_array_tasks=1000,max_wall_minutes=360,max_cpus_per_task=32,max_memory_per_task_mb=480000,max_cpus_per_gpu=8,max_memory_per_gpu_mb=120000))
 f=tmp/'pre.json';f.write_text(json.dumps(p));return str(f)
def paso(txt,*a):
 b=io.StringIO();ok='SIGUE'
 with contextlib.redirect_stdout(b),contextlib.redirect_stderr(b):
  try:
   if a[0]=='concilia':
    c=G.main(['--reconcile','--preflight',pre(),'--ledger',str(led)])
    if c:ok='BLOQUEADO'
   else:sys.argv=['x',*a,'--submit','--preflight',pre()];L.main()
  except (SystemExit,Exception) as e:ok=f'BLOQUEADO ({type(e).__name__}: {str(e)[:90]})'
 m=[l for l in b.getvalue().splitlines() if 'blocked' in l];print(f'{txt:45s}',ok,m[-1][:150] if m else '')
with patch.object(subprocess,'run',corre),patch('socket.gethostname',lambda:'h'),patch('shutil.which',lambda x:'/falso/'+x):
 (da/'FALLA').write_text('pilot-b2.5')
 paso('piloto (falla 1 de 3)','pilot','--max-gpu-hours','99');paso('conciliar','concilia');(da/'FALLA').unlink()
 paso('dev con el piloto incompleto','dev','--max-gpu-hours','9999');paso('repetir el piloto','pilot','--max-gpu-hours','99')
 if '--retry' in (W/'launch_control.py').read_text():
  paso('reintento 1 (solo lo que falta)','pilot','--retry','1','--max-gpu-hours','99');paso('conciliar','concilia')
 paso('dev','dev','--max-gpu-hours','9999')
 e=(da/'ejecutadas.txt').read_text().split();print('piloto: ejecuciones',sum(x.startswith('pilot') for x in e),'| dev: ejecuciones',sum(not x.startswith('pilot') for x in e))
 paso('conciliar','concilia');paso('test','test','--max-gpu-hours','9999')
 print('filas de test:',len(json.loads((out/'plans/test.json').read_text())) if (out/'plans/test.json').exists() else 0)
shutil.rmtree(tmp)
