from pathlib import Path
import zipfile,hashlib
files='README19.md LICENSE-QWEN experiment.py download18.py second.py source16.py extra.py run19.sh model.py fast.py body16.py rates16.py gemm.cpp kernel.cpp config.json b1 b2 b3 b4 test7.npy cal7.npy reference15.npz scores19.npz results19.txt body19.log download18.log extra.log head19.log archive19.py code19.py tc19.cpp body19.py head19.py emb19.py emb19.log distill19.npy pack19.py pack19.log awfetch.py awscore.py aw1 aw2 awscore.log awfetch.log awloss.npz report19.py compare19.py'.split()
files+=['audit19.py','audit19.txt']
files+=[f'learn19_{i}.npz' for i in range(28)]
out='/mnt/data/WeightLab_19.zip'
Path('/mnt/data').mkdir(exist_ok=True,parents=True)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for k in files:z.write(k)
 z.writestr('SHA256SUMS',''.join(hashlib.sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n' for p in files))
with zipfile.ZipFile(out) as z:assert not z.testzip()
print(len(files),Path(out).stat().st_size)
