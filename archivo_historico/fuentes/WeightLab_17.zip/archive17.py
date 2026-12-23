import os,hashlib,zipfile
from pathlib import Path
out='/mnt/data/WeightLab_17.zip'
files=['audit17.py','audit17.txt','LEEME17.md','LICENSE-QWEN','run17.sh','train.npy','cal7.npy','test7.npy','kernel.cpp','gemm.cpp','source16.py','rates16.py','body16.py','model.py','fast.py','tokenize17.py','stage17.py','stream17.py','save17.py','get17.py','fetch_head17.py','prepare17.py','dictionary.py','memory17.py','head17.py','eval17.py','summary17.py','archive17.py','s27.npz','scores16.npz','reference15.npz','config.json','b1','b2','b3','b4','gated.npz','gate.npy','norm.npy','soft.npz','dict17.npz','cols.npy','gate0.npz','gate1.npz','weights_fixed.npy','weights_neural.npy','neural_p.npy','head17.npz','results17.json','summary17.txt','memory.log','dict.log','stream.log','get.log','prepare.log','restore.log','eval.log','save.log']
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for k in files:z.write(k)
 z.writestr('SHA256SUMS',''.join(hashlib.sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n' for p in files))
with zipfile.ZipFile(out) as z:assert not z.testzip()
print(len(files),Path(out).stat().st_size)
