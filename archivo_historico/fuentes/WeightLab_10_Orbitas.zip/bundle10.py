"""Private science archive, including the integer witnesses but not model weights."""
import sys,os,zipfile,hashlib,shutil,json
from pathlib import Path
from paths import out
from zipfile import ZipFile,ZIP_DEFLATED
keep='''LICENSE-QWEN NOTICE README.md story.py plantilla.md bundle10.py Diagnostico.md Teoria.md Precedentes.md Control.md AntecedentesSalida.md Certificado.md
protocol.md protocol_extra.md factorial.md salida.md protocol.sha256 protocol_extra.sha256 factorial.sha256 salida.sha256
audit10.py quickproof.py tables10.py blocks.py lean.py runfast.py model.py source.py vocab.py kernel.cpp e8.py entropy.py entropy.cc lattice.py lattice.cc paths.py 
prepare.py init.py matched.py replay.py scoring.py patch.py analyze.py certificate.py integridad.py infer.py package.py teoria_test.py run.sh 
config.json past12.npz test7.npy cal7.npy extra.npy environment.txt requirements.txt
download.log fetch.log source_hashes.txt emb.log head.log init.log blocks.log speed.log lean.log lean2.log matched.log replay.log replay_mid.log replay2.log
testcert.log checks.log matched_sizes.json gains.json manifest.json patch.log scmain.log scextra.log size.log cert.log results.log checked.log final.log
score_main.npz score_extra.npz score_past.npz score_check.npz certificate.json results.json residuals.npy blocks.csv windows_main.csv windows_extra.csv 
WeightLab_10_Orbitas.md archives.json temperature.py temperatura.md temperatura.sha256 beta.log beta.f32 beta.json beta_scores.npz clean.log'''.split()
def build():
 target=Path(os.environ.get('DEST','/mnt/data'))/'WeightLab_10_Orbitas.zip'
 assert not target.exists()
 files=[Path(n) for n in keep]
 for name in ('main','extra'):
  for pref in ('witness_','dual_witness_'):files.append(out/(pref+name+'.npz'))
 assert all(p.exists() for p in files),[str(p) for p in files if not p.exists()]
 names=set();sums=[]
 with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=4) as z:
  def add(name,data):
   assert name not in names
   names.add(name)
   z.writestr(name,data)
   sums.append(hashlib.sha256(data).hexdigest()+'  '+name)
  for p in files:add(p.name,p.read_bytes())
  for i in [1,2]:
   p=Path('g'+str(i));s=p.read_bytes()
   add(p.name,s[:8+int.from_bytes(s[:8],'little')])
  z.writestr('SHA256SUMS','\n'.join(sums)+'\n')
 with ZipFile(target) as z:assert z.testzip() is None
 print('package',len(names),target.stat().st_size)
if __name__=='__main__':build()
