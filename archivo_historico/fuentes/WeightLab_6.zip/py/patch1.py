"""Reproduce the exact feedback variant from the delivered Mix archive without FP16."""
from pathlib import Path
import hashlib,shutil,sys
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
original='1000_mix.bin';out='1000_feedback.bin'
A='9740c0ea7736164bf755c754c999d1c1bb05976753197024982eed687d64cb4f'
B='e9951f6867f761c3eaea770a654f2d781c3bc554510e4a3ddacaa703298fbcdb'
assert sha(original)==A
if 'extract' in sys.argv:
 from model import Model
 m=Model(1000,'feedback');assert sha(out)==B
 with open('feedback.bias','wb') as f:
    for l in range(16):
        _,_,o,n=m.idx[f'gpt_neox.layers.{l}.mlp.dense_4h_to_h.bias'][0]
        m.file.seek(o)
        f.write(o.to_bytes(8,'little')+m.file.read(n))
else:
 assert not Path(out).exists(), 'Move existing feedback file to a safe place first'
 shutil.copyfile(original,out)
 with open('feedback.bias','rb') as f,open(out,'r+b') as g:
    for _ in range(16):
        off=int.from_bytes(f.read(8),'little');b=f.read(4097)
        assert off+len(b)<=313912298 and len(b)==4097 and b[:1]==b'F'
        g.seek(off);g.write(b)
    assert not f.read(1)
 assert sha(out)==B
 print(out,'OK',B)
