import json,urllib.request as U
g=lambda u:json.load(U.urlopen(U.Request(u,headers={'User-Agent':'python'}),timeout=20))
for a,q in(('blockblockblock','Qwen2.5-0.5B-Instruct-exl3'),('turboderp','Qwen2.5')):
    for m in g(f'https://huggingface.co/api/models?author={a}&search={q}&limit=40'):print(m['id'])
for m in('turboderp/Qwen2.5-7B-Instruct-exl3','blockblockblock/Qwen2.5-0.5B-Instruct-exl3-4.5bpw'):
    for r in g(f'https://huggingface.co/api/models/{m}/refs')['branches']:
        t=g(f'https://huggingface.co/api/models/{m}/tree/{r["name"]}');print(m,r['name'],{x['path']:x['size'] for x in t if x['path'].endswith(('safetensors','.json')) and x['size']>1000})
# tensor headers of the 0.5B EXL3
import struct
u='https://huggingface.co/blockblockblock/Qwen2.5-0.5B-Instruct-exl3-4.5bpw/resolve/main/model.safetensors'
try:
    b=U.urlopen(U.Request(u,headers={'Range':'bytes=0-400000','User-Agent':'python'}),timeout=30).read(400001);n=struct.unpack('<Q',b[:8])[0];h=json.loads(b[8:8+n]);print(len(h));
    for k in list(h):
        if '.layers.3.' in k or 'layers' not in k:print(k,h[k]if k=='__metadata__' else(h[k]['dtype'],h[k]['shape']))
except Exception as e:print('ERR',e)
