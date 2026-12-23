"""Execute one frozen trial; completion is checked by a content fingerprint."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
stage=sys.argv[1];i=int(sys.argv[2]);root=Path(os.environ['WL_OUT']);data=Path(os.environ['WL_DATA']);planroot=Path(os.environ['WL_PLAN_DIR'])
if stage not in {'pilot','dev','test'}:raise ValueError('unknown stage')
planfile=planroot/(stage+'.json');rows=json.loads(planfile.read_text())
lista=os.environ.get('WL_MANIFEST',stage)  # en un reintento, solo las filas que faltan; siempre parte del manifiesto congelado
if lista!=stage:
 allrows=rows;rows=json.loads((planroot/(lista+'.json')).read_text())
 if any(r not in allrows for r in rows):raise ValueError('retry row outside frozen stage manifest')
if not 0<=i<len(rows):raise ValueError('array index outside immutable manifest')
r=rows[i];d=root/stage/r['family']/r['tag'];d.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
code_identity=json.loads((root/'campaign_identity.json').read_text())['source_sha256']
for filename,expected in code_identity.items():
 if sha(filename)!=expected:raise ValueError('Code changed after campaign freeze: '+filename)
identity={'row':r,'stage':stage,'plan_sha256':sha(planfile),'run_model_sha256':sha('run_model.py'),'codec_cpp_sha256':sha('codec.cpp'),'codec_py_sha256':sha('codec.py'),'data':{s:sha(data/(s+'.jsonl')) for s in ('cal','dev','test') if s!='test' or stage=='test'},'model_config_sha256':sha(Path(r['model'])/'config.json')}
fingerprint=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest();complete=d/'completion.json'
if complete.exists():
 old=json.loads(complete.read_text())
 if old.get('fingerprint')!=fingerprint or not (d/'result.json').is_file() or old.get('result_sha256')!=sha(d/'result.json'):raise ValueError('Existing trial does not match code/data/config; use a new run directory')
 print('verified completed trial',d);sys.exit(0)
if (d/'result.json').exists():
 if lista==stage:raise ValueError('Unverified previous result exists; preserve and inspect before restart')
 k=0
 while (d/f'result.sin_verificar.{k}.json').exists():k+=1
 (d/'result.json').rename(d/f'result.sin_verificar.{k}.json')  # reintento explicito: se conserva, no se usa
cmd=[sys.executable,'run_model.py','--model',r['model'],'--data',str(data),'--out',str(d),'--bits',str(r['bits']),'--mask',str(r['mask']),'--stage',stage]
if r['reference']:cmd.append('--reference')
if stage=='test' and not r['reference'] and os.environ.get('WL_PACK','0')=='1':cmd.append('--pack')
print(r,flush=True);subprocess.run(cmd,check=True)
tmp=d/'completion.json.tmp';tmp.write_text(json.dumps({'fingerprint':fingerprint,'identity':identity,'result_sha256':sha(d/'result.json'),'resume_scope':'completed trial only; no intra-model quantization checkpoint'},indent=2));tmp.replace(complete)
