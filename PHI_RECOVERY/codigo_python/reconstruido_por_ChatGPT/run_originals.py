"""Run recovered scripts in isolated copies; original bytes remain unchanged."""
import argparse, pathlib, subprocess, sys, tempfile, shutil, json
p=argparse.ArgumentParser(); p.add_argument('--timeout',type=int,default=60); p.add_argument('--match',default='*'); a=p.parse_args(); root=pathlib.Path(__file__).resolve().parent; dest=root/'results'/'original_runs'; dest.mkdir(parents=True,exist_ok=True)
for src in sorted((root/'originals').glob('iag_q'+a.match+'.py')):
    with tempfile.TemporaryDirectory() as td:
        d=pathlib.Path(td); script=d/src.name; script.write_text(src.read_text().replace('/mnt/data/',str(d)+'/'))
        try:
            r=subprocess.run([sys.executable,str(script)],cwd=d,capture_output=True,text=True,timeout=a.timeout); info=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr)
        except subprocess.TimeoutExpired: info=dict(status='timeout')
        (dest/(src.stem+'.log.json')).write_text(json.dumps(info,indent=2));
        for f in d.glob('*.json'): shutil.copy2(f,dest/f.name)
        print(src.name,info.get('returncode',info.get('status')))
