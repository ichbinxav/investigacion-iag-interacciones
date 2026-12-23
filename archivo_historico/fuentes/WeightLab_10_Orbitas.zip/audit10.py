"""Read-only local audit. OMP_THREAD_LIMIT=1 OPENBLAS_NUM_THREADS=1 python -B audit10.py"""
import os,json,ctypes as ct, hashlib, math
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
cache=Path(os.environ.get('WLSRC','/dev/shm/o10'))
meta={};lengths=[]
for i in [1,2]:
 raw=(root/f'g{i}').read_bytes()
 pos=8+int.from_bytes(raw[:8],'little')
 data=json.loads(raw[8:pos]);data.pop('__metadata__',None)
 offsets=[]
 for k,v in data.items():
    a,b=v['data_offsets'];assert k not in meta
    meta[k]=(i,a+pos,b+pos,tuple(v['shape']),{'F16':'<f2','I32':'<u4'}[v['dtype']])
    offsets.append((a,b))
    assert b-a==math.prod(v['shape'])*np.dtype(meta[k][-1]).itemsize
 end=0
 for a,b in sorted(offsets):
    assert a==end
    end=b
 lengths.append((pos,end))
def read(k,layer):
 i,a,b,sh,dt=meta[k]
 if k.endswith('.scales'):
    base=meta['model.embed_tokens.weight' if i==1 else 'lm_head.weight'][2]
    path=cache/f'small{i}'
 else:
    base=min(v[1] for n,v in meta.items() if v[0]==i and n.startswith(f'model.layers.{layer}.') and n.endswith(('g_idx','qzeros','qweight')))
    path=cache/f'L{layer}_{i}'
 return np.memmap(path,mode='r',dtype=dt,offset=a-base,shape=sh)
def verify(layer):
 lib=ct.CDLL(str(root/'kernel.so'))
 lib.unpack.argtypes=[ct.c_void_p]*3+[ct.c_int]*2
 lib.unpack.restype=None
 nvalues=0;zcount=0;gcount=0
 for name in sorted(meta):
    if not name.startswith(f'model.layers.{layer}.') or not name.endswith('.qweight'):continue
    k=name[:-8];w=read(name,layer);s=read(k+'.scales',layer)
    z=read(k+'.qzeros',layer);g=read(k+'.g_idx',layer)
    assert np.array_equal(g,np.arange(len(g))//128)
    assert (z==0x77777777).all()
    zcount+=z.size;gcount+=len(g)
    for j in [0,len(s)//2,len(s)-2]:
        y=np.empty((256,w.shape[1]),'f')
        lib.unpack(w[16*j:].ctypes.data,s[j:].ctypes.data,y.ctypes.data,*y.shape)
        ref=np.empty_like(y)
        for t in range(8):
            ix=np.arange(j*128+t,(j+2)*128,8)
            q=((w[ix//8]>>(4*t))&15).astype('f')
            zero=np.empty_like(q)
            for u in range(8):
                zero[:,u::8]=((z[g[ix]]>>(4*u))&15)+1
            ref[t::8]=(q-zero)*s[g[ix]].astype('f')
        np.testing.assert_array_equal(y,ref)
        assert np.isfinite(y).all()
        nvalues+=y.size
        del y,ref,q,zero
 print('verified',layer,nvalues,'values',zcount,'qzero words',gcount,'gidx',flush=True)

def parameters():
    from collections import Counter
    cfg=json.loads((root/'config.json').read_text())
    q=cfg['quantization_config']
    assert (q['bits'],q['group_size'],q['quant_method'],q['sym'],q['desc_act'])==(4,128,'gptq',True,False)
    assert not cfg['tie_word_embeddings']
    B,H,I,V,K=28,3584,18944,152064,512
    assert (cfg['num_hidden_layers'],cfg['hidden_size'],cfg['intermediate_size'],cfg['vocab_size'],
            cfg['num_key_value_heads']*H//cfg['num_attention_heads'])==(B,H,I,V,K)
    declared={}
    for l in range(B):
        prefix=f'model.layers.{l}.'
        for name,d,m in [('self_attn.q',H,H),('self_attn.k',H,K),('self_attn.v',H,K),('self_attn.o',H,H),
                         ('mlp.up',H,I),('mlp.gate',H,I),('mlp.down',I,H)]:
            k=prefix+name+'_proj.'
            for tag,sh in [('qweight',(d//8,m)),('qzeros',(d//128,m//8)),('scales',(d//128,m)),('g_idx',(d,))]:
                declared[k+tag]=(sh,'<f2' if tag=='scales' else '<u4')
            if name in ('self_attn.q','self_attn.k','self_attn.v'): declared[k+'bias']=((m,),'<f2')
        for n in ('input_layernorm','post_attention_layernorm'):declared[prefix+n+'.weight']=((H,),'<f2')
    declared['model.norm.weight']=((H,),'<f2')
    declared['lm_head.weight']=declared['model.embed_tokens.weight']=((V,H),'<f2')
    assert declared=={k:v[3:] for k,v in meta.items()}
    tab=Counter()
    for k,(i,a,b,s,dt) in meta.items():
        tab[k if k in ('lm_head.weight','model.embed_tokens.weight') else k.split('.')[-1]]+=b-a
    proj=B*(2*H*H+2*K*H+3*I*H)
    total=proj+2*V*H+B*(3*H+2*K)+H
    assert proj==2*tab['qweight']
    assert total==proj+sum(tab[n] for n in ('weight','bias','model.embed_tokens.weight','lm_head.weight'))//2
    body=sum(tab[k] for k in ('qweight','scales','qzeros','g_idx'))
    full=sum(sum(t) for t in lengths)
    assert full==sum(tab.values())+sum(t[0] for t in lengths)
    print('tensors',len(meta),'bytes',dict(tab),'shards',lengths)
    print('params',total,'projection params',proj,'max_bytes_2.5',total*5//16)
    print('body_bpw',body*8/proj,'payload_bytes',sum(tab.values()),'payload_bpw',sum(tab.values())*8/total,
          'safetensors_bytes',full,'safetensors_bpw',full*8/total)

def logs():
    entries={}
    for file in ('download.log','fetch.log'):
        if not (root/file).is_file():
            print('Range log coverage not available',file)
            return
        for line in (root/file).read_text().splitlines():
            t=line.split()
            if len(t)==5 and t[1].isdigit():
                tag,i,a,b,z=t
                if tag in entries:assert entries[tag]==t
                assert len(z)==64 and int(z,16)>=0
                entries[tag]=t
    assert len(entries)==69
    for j in ('1','2'):
        h,n=lengths[int(j)-1];end=h
        for tag,i,a,b,z in sorted(entries.values(),key=lambda x:int(x[2])):
            if i==j:
                assert end==int(a)
                end=int(b)
        assert end==h+n
    print('69 ranges in joined logs, covering both payloads without omitted or overlapping bytes')

def grams(x,k):
    return {z.tobytes() for r in x for z in np.lib.stride_tricks.sliding_window_view(r,k)}
def windows():
    from itertools import combinations
    out=[]
    for name,n,digest in [
        ('cal7',6,'9cd347cc95c1c961723e4b346a303436c19e0b0b0f68861d3443075db83014f8'),
        ('test7',24,'d266685b70eebcebf1fb7b9ee5e2aff551d9759b8c6bef6b8963d80c52995376'),
        ('extra',16,'a2476acf3940c8900077a4aefe962105e334bf29b7543cc1f320828fda4df0f6')]:
        p=root/(name+'.npy');a=np.load(p,allow_pickle=False)
        assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
        assert a.shape==(n,129) and a.dtype=='<i4' and a.min()>=0 and a.max()<152064
        out.append(a)
        print(name,a.shape,'IDs',a.min(),a.max(),digest)
    cal,test,extra=out
    groups=dict(cal=cal,primary=test[:8],remaining=test[8:],extra=extra)
    assert len(grams(np.vstack(out),129))==46
    for (a,x),(b,y) in combinations(groups.items(),2):
        k=1
        while grams(x,k)&grams(y,k):k+=1
        print(a,b,'longest_common_run',k-1)
        assert k<=7
    # Recreate previous short-window selection from /tmp/w12/lab.py.
    old=[]
    for a,n in ((cal,2),(test,4)):
        hits=[]
        for i,row in enumerate(a):
            for j in range(len(row)-24):
                if row[j:j+24].max()<24576:
                    hits.append((i,j));old.append(row[j:j+25]);break
            if len(hits)==n:break
        print('previous positions',hits)
    file=Path(os.environ.get('W12','/tmp/w12'))/'scores.npz'
    if file.is_file():
        with np.load(file,allow_pickle=False) as scores:np.testing.assert_array_equal(scores['ids'],old)
        print('old scores: identical ID windows')
    return out

def regenerate(data):
    from tokenizers import Tokenizer
    corpus=Path(os.environ.get('WLCORPUS',root.parent/'quad'/'corpus'))
    prev=Path(os.environ.get('WL9',root.parent/'robust'))
    tokpath=prev/'tokenizer.json'
    assert hashlib.sha256(tokpath.read_bytes()).hexdigest()=='c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539'
    tok=Tokenizer.from_file(str(tokpath))
    def text(split,digest):
        b=(corpus/('wikitext-'+split+'.txt')).read_bytes()
        assert hashlib.sha256(b).hexdigest()==digest
        return b.decode('utf-8')
    v=text('validation','b44fb967f92b525731216a507d1fbc44b97446b7ef0a2b4d1a893f81f1bbc29e')
    t=text('test','696cca6b65a171b0a358a4be6732cdfdf2dd6164a32e20fd70e3c13fc4dfae83')
    def ids(s):return np.array(tok.encode(s,add_special_tokens=False).ids,dtype='<i4')
    for s,start,target in ((v[:150000],300,data[0]),(t[:350000],8000,data[1])):
        x=ids(s)
        offsets=np.linspace(start,len(x)-129,len(target),dtype=int)
        assert min(np.diff(offsets))>=129
        np.testing.assert_array_equal(np.array([x[i:i+129] for i in offsets]),target)
        print('prefix token positions',offsets.tolist())
    seen=grams(data[0],24)|grams(data[1],24)|grams(np.load(prev/'test.npy'),24)
    x=ids(t[500000:]);grid=np.linspace(0,len(x),17,dtype=int);offsets=[]
    for a,b in zip(grid,grid[1:]):
        for i in range(a,b-129,129):
            g=grams([x[i:i+129]],24)
            if not (g&seen):seen.update(g);offsets.append(i);break
    np.testing.assert_array_equal(np.array([x[i:i+129] for i in offsets]),data[2])
    print('tail token positions',offsets)
    print('WikiText windows reconstructed exactly')

if __name__=='__main__':
    import sys,resource
    parameters()
    logs()
    data=windows()
    if '--kernel' in sys.argv:verify(int(os.environ.get('WLAUDITLAYER','0')))
    if '--corpus' in sys.argv:regenerate(data)
    print('peak RSS (KiB on Linux)',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
