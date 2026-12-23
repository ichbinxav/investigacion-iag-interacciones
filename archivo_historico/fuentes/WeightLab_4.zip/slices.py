"""Public HTTP ranges. Only layer 0 query weights, never a full model."""
from pathlib import Path
import urllib.request as U, sys, json, concurrent.futures as cf,hashlib,time
specs={
 'm47':('mistralai/Mixtral-8x7B-v0.1','fc7ac94680e38d7348cfa806e51218e6273104b0',19,6504,3122741248,4096),
 'b72':('Qwen/Qwen2.5-72B','efba10c8e54e91e0d9570ab5f7b51a958474d4cb',37,1160,3611314176,8192),
 'm141':('mistralai/Mixtral-8x22B-v0.1','e1cd34ff1747406fb2277635ed25242803009bc2',59,3592,4910579712,6144),
 'b32':('Qwen/Qwen2.5-32B','1818d35814b8319459f4bd55ed1ac8709630f003',17,3792,2469429248,5120),
 'b7':('Qwen/Qwen2.5-7B','d149729398750b98c0af14eb82c78cfe92750796',4,9368,1526749184,3584)}
key='model.layers.0.self_attn.q_proj.weight'
def fetch(name):
    repo,rev,f,h,pos,d=specs[name]
    url=f'https://huggingface.co/{repo}/resolve/{rev}/model-00001-of-{f:05d}.safetensors'
    off=h+8+pos;end=off+d*d*2
    p=Path(name);p.mkdir(exist_ok=True)
    file=p/'query.bf16'
    if not file.exists():
        for attempt in range(2):
            try:
                with U.urlopen(U.Request(url,headers={'Range':f'bytes={off}-{end-1}'}),timeout=120) as a,(p/'part').open('wb') as out:
                    assert a.status==206 and a.headers['Content-Range'].startswith(f'bytes {off}-{end-1}/'),a.headers['Content-Range']
                    while b:=a.read(1<<20):out.write(b)
                    assert out.tell()==end-off
                (p/'part').rename(file);break
            except Exception as e:print(name,e,flush=True);time.sleep(2)
    with file.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    info=dict(repo=repo,revision=rev,url=url,range_bytes_inclusive=[off,end-1],sha256=sha,shape=[d,d],name=key)
    if (p/'source.json').exists():assert json.loads((p/'source.json').read_text())==info
    (p/'source.json').write_text(json.dumps(info,indent=2))
    print(name,info,flush=True)
def matrix(m):
    from model import bf
    import numpy as np
    d=specs[m][-1];a=np.memmap(m+'/query.bf16',dtype='<u2',mode='r',shape=(d,d))
    return a
if __name__=='__main__':
    with cf.ThreadPoolExecutor(3) as ex:list(ex.map(fetch,sys.argv[1:] or specs))
