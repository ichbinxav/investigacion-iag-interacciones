"""Synthetic submission-control tests; never contacts Slurm."""
import copy,datetime as dt,json,subprocess,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import resource_gate as g

class GateTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  self.script=self.root/'job.sh';self.script.write_text('#!/bin/sh\nexit 0\n');self.ledger=self.root/'ledger.json';self.receipt=self.root/'receipt.json'
  self.plan=dict(schema_version=1,campaign='WeightLab',stage='pilot',account='test-account',partition='test-partition',tasks=2,parallel=2,gpus_per_task=1,cpus_per_task=8,mem_per_task_mb=120000,wall_minutes=90,max_gpu_hours=3,script=str(self.script),workdir=str(self.root),export={})
  self.now=dt.datetime.now(dt.timezone.utc)
  self.pre=dict(schema_version=1,cluster='Leonardo',verified_at=self.now.isoformat(),login_host='synthetic-host',account='test-account',authorization_verified=True,quota_verified=True,authorized_campaigns=['WeightLab','Interacciones'],authorized_partitions=['test-partition'],global_ledger_path=str(self.ledger),authorization_evidence='synthetic',quota_evidence='synthetic',gpu_hour_conversion_evidence='synthetic',remaining_gpu_hours=100,allocation_expires_at=(self.now+dt.timedelta(days=1)).isoformat(),active_jobs=[],active_jobs_complete=True,limits=dict(max_concurrent_gpus=8,max_array_tasks=1000,max_wall_minutes=360,max_cpus_per_task=32,max_memory_per_task_mb=480000,max_cpus_per_gpu=8,max_memory_per_gpu_mb=120000))
  self.empty=dict(schema_version=1,global_gpu_limit=8,reservations=[])
 def test_stale_unknown_or_different_ledger_rejected(self):
  for change in ({'verified_at':(self.now-dt.timedelta(minutes=16)).isoformat()},{'quota_verified':False},{'remaining_gpu_hours':None},{'global_ledger_path':str(self.root/'other.json')}):
   pre=dict(self.pre,**change)
   with self.assertRaises((ValueError,TypeError)):g.validate_preflight(pre,self.plan,self.ledger,self.now)
 def test_shared_campaign_limit_and_balance(self):
  ledger=copy.deepcopy(self.empty);ledger['reservations']=[dict(campaign='Interacciones',state='submitted',reserved_concurrent_gpus=6,worst_case_gpu_hours=80,slurm_job_id='100')]
  resources=g.inspect_plan(self.plan);g.check_ledger(ledger,self.pre,resources)
  ledger['reservations'][0]['reserved_concurrent_gpus']=7
  with self.assertRaisesRegex(ValueError,'shared GPU'):g.check_ledger(ledger,self.pre,resources)
  ledger['reservations'][0]['reserved_concurrent_gpus']=6;ledger['reservations'][0]['worst_case_gpu_hours']=98
  with self.assertRaisesRegex(ValueError,'balance'):g.check_ledger(ledger,self.pre,resources)
 def test_untracked_jobs_count_and_tracked_jobs_not_double_counted(self):
  ledger=copy.deepcopy(self.empty);ledger['reservations']=[dict(state='submitted',reserved_concurrent_gpus=6,worst_case_gpu_hours=1,slurm_job_id='100')]
  self.pre['active_jobs']=[{'job_id':'100_0','gpus':1}];g.check_ledger(ledger,self.pre,g.inspect_plan(self.plan))
  self.pre['active_jobs'].append({'job_id':'200','gpus':1})
  with self.assertRaises(ValueError):g.check_ledger(ledger,self.pre,g.inspect_plan(self.plan))
 def test_cpu_memory_and_afterany_rejected(self):
  self.plan['cpus_per_task']=16
  with self.assertRaisesRegex(ValueError,'per-GPU'):g.validate_preflight(self.pre,self.plan,self.ledger,self.now)
  self.plan['cpus_per_task']=8;self.plan['dependency']='afterany:100'
  with self.assertRaisesRegex(ValueError,'afterok'):g.inspect_plan(self.plan)
 def test_ambiguous_submission_retains_reservation(self):
  with patch.object(g.socket,'gethostname',return_value='synthetic-host'),patch.object(g.shutil,'which',return_value='/fake/sbatch'),patch.object(g.subprocess,'run',side_effect=subprocess.TimeoutExpired('sbatch',60)):
   with self.assertRaises(subprocess.TimeoutExpired):g.submit(self.plan,self.pre,self.ledger,self.receipt)
  self.assertEqual(g.load(self.ledger)['reservations'][0]['state'],'submission_uncertain')
  self.assertEqual(g.load(self.receipt)['state'],'submission_uncertain')
 def test_array_job_display_id_required_not_jobidraw(self):
  raw='101|COMPLETED|0:0|gres/gpu=1|3600\n102|COMPLETED|0:0|gres/gpu=1|1800\n'
  with self.assertRaisesRegex(ValueError,'every exact'):g.terminal_accounting(raw,'100',2)
  display='100_0|COMPLETED|0:0|gres/gpu=1|3600\n100_1|COMPLETED|0:0|gres/gpu=1|1800\n'
  rows=g.terminal_accounting(display,'100',2);self.assertEqual(sum(r['gpu_hours'] for r in rows.values()),1.5)
 def test_reconcile_queries_display_jobid_and_preserves_usage(self):
  row=dict(state='submitted',plan=self.plan,slurm_job_id='100',reservation_id='synthetic',receipt_path=str(self.receipt),reserved_concurrent_gpus=2,worst_case_gpu_hours=3)
  ledger=copy.deepcopy(self.empty);ledger['reservations'].append(row);g.save(self.ledger,ledger)
  output='100_0|COMPLETED|0:0|gres/gpu=1|3600\n100_1|COMPLETED|0:0|gres/gpu=1|1800\n'
  with patch.object(g.socket,'gethostname',return_value='synthetic-host'),patch.object(g.shutil,'which',return_value='/fake/sacct'),patch.object(g.subprocess,'run',return_value=subprocess.CompletedProcess([],0,output,'')) as call:
   g.reconcile(self.pre,self.ledger)
   self.assertIn('--format=JobID%64,State,ExitCode,AllocTRES,ElapsedRaw',call.call_args.args[0])
   self.assertNotIn('--format=JobIDRaw,State,ExitCode,AllocTRES,ElapsedRaw',call.call_args.args[0])
  saved=g.load(self.ledger)['reservations'][0];self.assertEqual(saved['state'],'released');self.assertEqual(saved['consumed_gpu_hours'],1.5)
 def test_incomplete_or_running_array_cannot_release(self):
  for output in ('100_0|COMPLETED|0:0|gres/gpu=1|3600\n','100_0|RUNNING|0:0|gres/gpu=1|3600\n100_1|COMPLETED|0:0|gres/gpu=1|1\n'):
   with self.assertRaises(ValueError):g.terminal_accounting(output,'100',2)

if __name__=='__main__':unittest.main()
