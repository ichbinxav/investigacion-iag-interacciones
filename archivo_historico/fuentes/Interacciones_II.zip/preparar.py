"""Genera H0 a H18 a partir del cuarto fichero safetensors original de Qwen."""
import json,sys,hashlib
from pathlib import Path
src=Path(sys.argv[1]);dst=Path(sys.argv[2]) if len(sys.argv)>2 else Path('banco')
dst.mkdir(exist_ok=True,parents=True)
with src.open('rb') as f:
 n=int.from_bytes(f.read(8),'little');assert 0<n<10**7
 d=json.loads(f.read(n))['lm_head.weight']
 assert d['dtype']=='BF16' and d['shape']==[152064,3584]
 a,b=d['data_offsets'];assert b-a==1089994752
 f.seek(8+n+a)
 for i in range(19):
    data=f.read(min(8192,152064-8192*i)*3584*2)
    assert len(data)==min(8192,152064-8192*i)*3584*2
    path=dst/f'H{i}'
    if path.exists():assert path.read_bytes()==data
    else:path.write_bytes(data)
    print(path,hashlib.sha256(data).hexdigest())
 assert f.tell()==8+n+b
