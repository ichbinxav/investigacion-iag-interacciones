"""Reproduce the full H116 branch in an isolated copy. No network."""
from pathlib import Path
import sys,subprocess,tempfile,shutil,json
def main():
    if not __debug__:
        raise RuntimeError('Usar Python sin -O')
    base=Path(__file__).parent.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)/'H116'
        shutil.copytree(base,folder,ignore=shutil.ignore_patterns('out','__pycache__','*.log'))
        def call(*args):
            print('Ejecutando',*args,flush=True)
            subprocess.run([sys.executable,'-B',*map(str,args)],cwd=folder,check=True)
        for script in ('checker','compact_check','finite_audit','cancel','separation',
                       'protection/test_audit','run','feedback','transfer','distant','limits'):
            call(script+'.py')
        def batch(seed):
            for script,commands in [('isolated.py',['acquire','audit']),('reduced.py',['freeze','audit','history'])]:
                for cmd in commands:
                    call(script,cmd,seed)
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(batch,(800000,3235101,13003133,73002113)))
        checked=0
        for file in sorted((folder/'out').glob('*.json')):
            orig=base/'out'/file.name
            assert json.loads(orig.read_text())==json.loads(file.read_text()),file.name
            checked+=1
        print('Resultados JSON idénticos',checked)
if __name__=='__main__':main()
