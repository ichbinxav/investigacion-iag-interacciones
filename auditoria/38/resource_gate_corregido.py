#!/usr/bin/env python3
"""Shared fail-closed Slurm budget gate; quota is never invented or inferred."""
import argparse, datetime as dt, fcntl, hashlib, json, math, os, re, shutil, socket, subprocess, sys, uuid
from pathlib import Path

def require(ok, message):
    if not ok: raise ValueError(message)

def load(path):
    def unique(pairs):
        value = {}
        for key, item in pairs:
            require(key not in value, 'duplicate JSON key: ' + key); value[key] = item
        return value
    return json.loads(Path(path).read_text(), object_pairs_hook=unique)

def save(path, data):
    path = Path(path); tmp = path.with_name(path.name + '.tmp-' + uuid.uuid4().hex)
    with tmp.open('x') as out:
        json.dump(data, out, indent=2, allow_nan=False); out.flush(); os.fsync(out.fileno())
    os.replace(tmp, path)

def stamp(value):
    require(isinstance(value, str), 'timestamp missing')
    value = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
    require(value.tzinfo is not None, 'timestamp must have timezone'); return value

def number(value, name, minimum=0):
    require(type(value) in (float, int) and math.isfinite(value) and value >= minimum, name + ' must be known, finite and >= ' + str(minimum)); return value

def integer(value, name, minimum=1):
    require(type(value) is int and value >= minimum, name + ' must be integer >= ' + str(minimum)); return value

def inspect_plan(plan):
    require(plan.get('schema_version') == 1, 'plan schema_version must be 1')
    require(plan.get('campaign') in {'WeightLab', 'Interacciones'}, 'unsupported campaign')
    for key in ('stage','account','partition'):
        require(isinstance(plan.get(key),str) and re.fullmatch(r'[A-Za-z0-9_.-]+',plan[key]), 'invalid '+key)
    for key in ('tasks','parallel','gpus_per_task','cpus_per_task','mem_per_task_mb','wall_minutes'): integer(plan.get(key),key)
    parallel = min(plan['tasks'],plan['parallel'])*plan['gpus_per_task']
    hours = plan['tasks']*plan['gpus_per_task']*plan['wall_minutes']/60
    require(parallel<=8, 'plan exceeds shared eight-GPU ceiling')
    require(hours<=number(plan.get('max_gpu_hours'),'max_gpu_hours',0.000001), 'stage worst-case GPU-hours exceed explicit budget')
    for key in ('script','workdir'):
        require(isinstance(plan.get(key),str) and Path(plan[key]).is_absolute(),key+' must be absolute')
    require(Path(plan['script']).is_file(),'script missing'); require(Path(plan['workdir']).is_dir(),'workdir missing')
    if plan.get('dependency'): require(re.fullmatch(r'afterok:[0-9]+(?::[0-9]+)*',plan['dependency']), 'only afterok dependencies allowed')
    require(isinstance(plan.get('export',{}),dict),'export must be object')
    for key,value in plan.get('export',{}).items():
        require(re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',key) and isinstance(value,str) and not any(c in value for c in (',','\n','\x00')),'invalid export')
    return {'worst_case_gpu_hours':hours,'reserved_concurrent_gpus':parallel}

def validate_preflight(pre,plan,ledger_path,now=None):
    now=now or dt.datetime.now(dt.timezone.utc)
    require(pre.get('schema_version')==1 and pre.get('cluster')=='Leonardo','Leonardo preflight missing')
    require(0<=(now-stamp(pre.get('verified_at'))).total_seconds()<=900,'preflight must be <=15 minutes old')
    require(pre.get('account')==plan['account'],'account differs from verified preflight')
    require(pre.get('authorization_verified') is True and pre.get('quota_verified') is True,'authorization and quota must be verified, not unknown')
    require(plan['campaign'] in pre.get('authorized_campaigns',[]),'campaign not authorized')
    require(plan['partition'] in pre.get('authorized_partitions',[]),'partition not authorized')
    require(Path(pre.get('global_ledger_path','')).is_absolute() and Path(pre['global_ledger_path']).resolve()==Path(ledger_path).resolve(),'preflight must identify SAME absolute shared ledger')
    for field in ('authorization_evidence','quota_evidence','gpu_hour_conversion_evidence','login_host'):
        require(isinstance(pre.get(field),str) and pre[field].strip(),field+' missing')
    number(pre.get('remaining_gpu_hours'),'remaining_gpu_hours')
    if plan.get('expected_storage_bytes',0):
        integer(plan['expected_storage_bytes'],'expected_storage_bytes')
        require(pre.get('storage_verified') is True,'storage availability unknown')
        require(pre.get('storage_path')==plan.get('storage_root'),'storage snapshot path differs')
        require(number(pre.get('storage_free_bytes'),'storage_free_bytes')>=plan['expected_storage_bytes'],'insufficient verified storage')
    limits=pre.get('limits',{})
    for field in ('max_concurrent_gpus','max_array_tasks','max_wall_minutes','max_cpus_per_task','max_memory_per_task_mb','max_cpus_per_gpu','max_memory_per_gpu_mb'): integer(limits.get(field),'limits.'+field)
    resources=inspect_plan(plan)
    for value,limit in ((resources['reserved_concurrent_gpus'],'max_concurrent_gpus'),(plan['tasks'],'max_array_tasks'),(plan['wall_minutes'],'max_wall_minutes'),(plan['cpus_per_task'],'max_cpus_per_task'),(plan['mem_per_task_mb'],'max_memory_per_task_mb')):
        require(value<=limits[limit],'project limit exceeded: '+limit)
    require(plan['cpus_per_task']<=plan['gpus_per_task']*limits['max_cpus_per_gpu'],'CPU request exceeds verified per-GPU accounting ratio')
    require(plan['mem_per_task_mb']<=plan['gpus_per_task']*limits['max_memory_per_gpu_mb'],'memory request exceeds verified per-GPU accounting ratio')
    require(stamp(pre.get('allocation_expires_at'))>now+dt.timedelta(minutes=plan['wall_minutes']),'allocation expires before runtime')
    require(isinstance(pre.get('active_jobs'),list) and pre.get('active_jobs_complete') is True,'complete active-job snapshot required')
    seen=set()
    for job in pre['active_jobs']:
        jid=str(job.get('job_id',''));require(re.fullmatch(r'[0-9]+(?:_[0-9]+)?',jid) and jid not in seen,'invalid/duplicate active job id')
        integer(job.get('gpus'),'active job GPU count',0);seen.add(jid)
    return resources

def check_ledger(ledger,pre,resources):
    require(ledger.get('schema_version')==1 and ledger.get('global_gpu_limit')==8 and isinstance(ledger.get('reservations'),list),'invalid shared ledger')
    pending=[r for r in ledger['reservations'] if r.get('state')!='released']
    tracked={str(r.get('slurm_job_id')) for r in pending if r.get('slurm_job_id')}
    untracked=sum(r['gpus'] for r in pre['active_jobs'] if str(r['job_id']).split('_')[0] not in tracked)
    reserved=sum(integer(r.get('reserved_concurrent_gpus'),'reserved GPUs') for r in pending)
    hours=sum(number(r.get('worst_case_gpu_hours'),'reserved hours') for r in pending)
    require(reserved+untracked+resources['reserved_concurrent_gpus']<=min(8,pre['limits']['max_concurrent_gpus']),'combined WeightLab + Interacciones + untracked jobs exceed shared GPU limit')
    require(hours+resources['worst_case_gpu_hours']<=pre['remaining_gpu_hours'],'insufficient known GPU-hour balance after reservations')

def build_command(plan,ledger,rid):
    logs=Path(plan['workdir'])/'logs';logs.mkdir(exist_ok=True)
    env=dict(plan.get('export',{}));env.update(AI_GLOBAL_LEDGER=str(Path(ledger).resolve()),AI_RESOURCE_RESERVATION_ID=rid,AI_EXPECTED_ACCOUNT=plan['account'])
    cmd=['sbatch','--parsable','--job-name='+plan['campaign']+'_'+plan['stage'],'--account='+plan['account'],'--partition='+plan['partition'],'--nodes=1','--ntasks=1','--cpus-per-task='+str(plan['cpus_per_task']),'--mem='+str(plan['mem_per_task_mb'])+'M','--gres=gpu:'+str(plan['gpus_per_task']),'--time='+str(plan['wall_minutes']),'--array=0-'+str(plan['tasks']-1)+'%'+str(plan['parallel']),'--chdir='+plan['workdir'],'--output='+str(logs/(plan['stage']+'-%A_%a.log')),'--export=ALL,'+','.join(k+'='+v for k,v in env.items())]
    if plan.get('dependency'):cmd+=['--dependency='+plan['dependency'],'--kill-on-invalid-dep=yes']
    return cmd+[plan['script']]

def submit(plan,pre,ledger_path,receipt):
    resources=validate_preflight(pre,plan,ledger_path)
    require(pre['login_host'] in {socket.gethostname(),socket.getfqdn()},'preflight belongs to a different host')
    require(shutil.which('sbatch') is not None,'sbatch unavailable; submission blocked')
    ledger_path=Path(ledger_path).resolve();receipt=Path(receipt).resolve()
    require(ledger_path.parent.is_dir() and receipt.parent.is_dir(),'ledger/receipt parent directories must exist')
    require(not receipt.exists(),'receipt exists: investigate instead of duplicating')
    with ledger_path.with_suffix(ledger_path.suffix+'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        ledger=load(ledger_path) if ledger_path.exists() else {'schema_version':1,'global_gpu_limit':8,'reservations':[]}
        check_ledger(ledger,pre,resources)
        identity=hashlib.sha256(json.dumps(plan,sort_keys=True).encode()).hexdigest()
        require(not any(r.get('plan_sha256')==identity and r.get('state')!='released' for r in ledger['reservations']),'plan already reserved/submitted')
        rid=uuid.uuid4().hex;command=build_command(plan,ledger_path,rid)
        entry=dict(resources,reservation_id=rid,campaign=plan['campaign'],stage=plan['stage'],account=plan['account'],plan_sha256=identity,state='reserved',slurm_job_id=None,receipt_path=str(receipt),script_sha256=hashlib.sha256(Path(plan['script']).read_bytes()).hexdigest(),created_at=dt.datetime.now(dt.timezone.utc).isoformat(),command=command,export=plan.get('export',{}),plan=plan)
        ledger['reservations'].append(entry);save(ledger_path,ledger);save(receipt,entry)
        try:
            r=subprocess.run(command,cwd=plan['workdir'],capture_output=True,text=True,timeout=60,check=False)
            jid=r.stdout.strip().split(';',1)[0]
            require(r.returncode==0 and re.fullmatch(r'[0-9]+',jid),'sbatch failed/ambiguous: '+r.stderr.strip())
            entry.update(state='submitted',slurm_job_id=jid)
        except Exception as exc:
            entry.update(state='submission_uncertain',error=str(exc));save(ledger_path,ledger);save(receipt,entry);raise
        save(ledger_path,ledger);save(receipt,entry);return entry

def terminal_accounting(output,jid,tasks):
    terminal={'COMPLETED','FAILED','CANCELLED','TIMEOUT','OUT_OF_MEMORY','NODE_FAIL','PREEMPTED','BOOT_FAIL','DEADLINE'}
    rows={}
    for line in output.splitlines():
        parts=line.strip().split('|')
        if len(parts)<5 or not re.fullmatch(re.escape(jid)+r'_[0-9]+',parts[0]):continue
        key,state,exitcode,tres,elapsed=parts[:5]
        require(key not in rows,'duplicate sacct task');state=state.split()[0].rstrip('+')
        require(state in terminal,'array still has nonterminal tasks')
        values=dict(x.split('=',1) for x in tres.split(',') if '=' in x)
        gpus=int(values['gres/gpu']) if 'gres/gpu' in values else sum(int(v) for k,v in values.items() if k.startswith('gres/gpu:'))
        seconds=int(elapsed);require(seconds>=0,'invalid elapsed time')
        require(gpus>0 or seconds==0,'missing GPU allocation evidence for nonzero runtime')
        rows[key]={'state':state,'exit_code':exitcode,'gpu_hours':gpus*seconds/3600}
    expected={jid+'_'+str(i) for i in range(tasks)}
    require(set(rows)==expected,'sacct must contain every exact terminal array task')
    return rows

def reconcile(pre,ledger_path):
    ledger_path=Path(ledger_path).resolve()
    require(pre.get('login_host') in {socket.gethostname(),socket.getfqdn()},'reconciliation must run on verified Leonardo login host')
    require(shutil.which('sacct') is not None,'sacct unavailable')
    with ledger_path.with_suffix(ledger_path.suffix+'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX);ledger=load(ledger_path);changed=[]
        blocked=[]
        for row in ledger['reservations']:
            if row.get('state')=='released':continue
            try:
                validate_preflight(pre,row['plan'],ledger_path)
                require(row.get('state')=='submitted' and re.fullmatch(r'[0-9]+',str(row.get('slurm_job_id',''))),'uncertain reservation requires identifying actual Slurm job before release')
                jid=str(row['slurm_job_id'])
                r=subprocess.run(['sacct','-n','-P','-j',jid,'--format=JobID%64,State,ExitCode,AllocTRES,ElapsedRaw'],capture_output=True,text=True,timeout=60,check=True)
                details=terminal_accounting(r.stdout,jid,row['plan']['tasks'])
                row.update(state='released',consumed_gpu_hours=sum(v['gpu_hours'] for v in details.values()),terminal_tasks=details,reconciled_at=dt.datetime.now(dt.timezone.utc).isoformat())
                save(ledger_path,ledger)
                if row.get('receipt_path'):save(row['receipt_path'],row)
                changed.append(row['reservation_id'])
            except (ValueError,KeyError,subprocess.SubprocessError) as exc:
                # One unresolved reservation keeps its own hold, never everybody else's.
                blocked.append({'reservation_id':row.get('reservation_id'),'error':str(exc)})
        return {'status':'partially_reconciled' if blocked else 'reconciled','released_reservations':changed,'still_blocked':blocked,'note':'Consumed hours are retained; available balance must come from a fresh quota snapshot.'}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--plan');p.add_argument('--preflight');p.add_argument('--ledger');p.add_argument('--receipt');p.add_argument('--submit',action='store_true');p.add_argument('--reconcile',action='store_true');a=p.parse_args(argv)
    try:
        if a.reconcile:
            require(a.preflight and a.ledger and not a.submit,'reconcile requires preflight and ledger, without --submit')
            print(json.dumps(reconcile(load(a.preflight),a.ledger),indent=2));return 0
        require(a.plan,'--plan required')
        plan=load(a.plan);resources=inspect_plan(plan)
        if not a.submit:print(json.dumps({'status':'dry_run_only','resources':resources,'submission_authorized':False},indent=2));return 0
        require(a.preflight and a.ledger and a.receipt,'submission requires fresh preflight, shared ledger and receipt')
        print(json.dumps(submit(plan,load(a.preflight),a.ledger,a.receipt),indent=2));return 0
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as exc:
        print(json.dumps({'status':'blocked','error':str(exc)}),file=sys.stderr);return 2

if __name__=='__main__':sys.exit(main())
