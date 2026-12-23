"""Una reserva dudosa delante de una terminada: el original no libera ninguna; el corregido libera la terminada y conserva la dudosa."""
import sys,copy,subprocess,importlib,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
def caso(nombre):
    g=importlib.import_module(nombre);sys.modules['resource_gate']=g;sys.modules.pop('test_resource_gate',None)
    T=importlib.import_module('test_resource_gate')
    r=unittest.TextTestRunner(verbosity=0,stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromModule(T))
    t=T.GateTests('test_incomplete_or_running_array_cannot_release');t.setUp()
    L=copy.deepcopy(t.empty)
    L['reservations']=[dict(state='submission_uncertain',plan=t.plan,slurm_job_id=None,reservation_id='dudosa',reserved_concurrent_gpus=2,worst_case_gpu_hours=3),
                       dict(state='submitted',plan=t.plan,slurm_job_id='100',reservation_id='terminada',reserved_concurrent_gpus=2,worst_case_gpu_hours=3)]
    g.save(t.ledger,L);out='100_0|COMPLETED|0:0|gres/gpu=1|3600\n100_1|COMPLETED|0:0|gres/gpu=1|1800\n'
    with patch.object(g.socket,'gethostname',return_value='synthetic-host'),patch.object(g.shutil,'which',return_value='/fake'),patch.object(g.subprocess,'run',return_value=subprocess.CompletedProcess([],0,out,'')):
        try:res=g.reconcile(t.pre,t.ledger)
        except ValueError as e:res='ERROR: '+str(e)
    est={x['reservation_id']:x['state'] for x in g.load(t.ledger)['reservations']};t.doCleanups()
    print(nombre,'| pruebas originales',r.testsRun,'fallos',len(r.failures)+len(r.errors),'|',est,'|',res)
caso('resource_gate');caso('resource_gate_corregido')
