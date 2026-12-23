import json,struct,urllib.request as U,collections
def hd(m,rev='main',f='model.safetensors'):
    r=lambda a,z:U.urlopen(U.Request(f'https://huggingface.co/{m}/resolve/{rev}/{f}',headers={'Range':f'bytes={a}-{z}','User-Agent':'python'}),timeout=30).read(z-a+1)
    n=struct.unpack('<Q',r(0,7))[0];return json.loads(r(8,7+n))
for m,rev in(('blockblockblock/Qwen2.5-0.5B-Instruct-exl3-3.0bpw','main'),('blockblockblock/Qwen2.5-0.5B-Instruct-exl3-4.0bpw','main'),('turboderp/Qwen2.5-7B-Instruct-exl3','3.0bpw'),('turboderp/Qwen2.5-7B-Instruct-exl3','4.0bpw')):
    h=hd(m,rev);h.pop('__metadata__',None);sz=lambda v:v['data_offsets'][1]-v['data_offsets'][0]
    body=aux=0;c=collections.Counter();oth={}
    for k,v in h.items():
        t=k.split('.')[-1]
        if 'layers' in k and t=='trellis':body+=sz(v);c[v['shape'][2]/16]+=1
        elif 'layers' in k and t in('suh','svh','su','sv','mcg','mul1'):aux+=sz(v)
        elif 'layers' not in k:oth[k]=(v['dtype'],v['shape'],sz(v))
    print(m,rev,'trellis',body,'aux',aux,'total cuerpo',body+aux,'bits',dict(c));print('   ',oth)
g=lambda u:json.load(U.urlopen(U.Request(u,headers={'User-Agent':'python'}),timeout=20))
q=g('https://huggingface.co/blockblockblock/Qwen2.5-0.5B-Instruct-exl3-3.0bpw/resolve/main/quantization_config.json');print({k:v for k,v in q.items() if k!='tensor_storage'})
print(json.dumps(q['tensor_storage'].get('model.layers.3.self_attn.q_proj'))[:600])
