"""Reproduce the exact comparison streams from two QO91 bases plus a set of replacement projections."""
import argparse
from eval9 import Portable,raw,frame,down
import numpy as np
from pathlib import Path
import struct,json,hashlib
def build(folder,num,tag,out):
 name='Qwen05-utf.qo' if num=='s' else 'Qwen15-utf.qo'
 m=Portable(folder/name)
 if num=='s':assert m.mode==3 and tag in ['base','limited','pick','poolutf','compact']
 else:assert m.mode==0 and tag in ['base','utf','pickutf','pick','poolutf','pool']
 compact=tag=='compact'
 mode=0 if num=='b' else 3 if compact else 1
 v=b'' if tag in ['base','pick','pool'] else m.utfdata
 if tag=='poolutf' and num=='s':v=(folder/'s.utf').read_bytes()
 sel=set()
 if tag in ('limited','pick','pickutf','poolutf','pool'):
    for rec in json.loads((folder/(num+'pooled.json')).read_text()):
        if tag in ('poolutf','pool') or rec['check']<rec['old']:sel.add(down(rec['i']))
 with out.open('xb') as f:
    m.fp.seek(0)
    magic,_,a,b,n=struct.unpack('<4sBIIQ',m.fp.read(21))
    f.write(struct.pack('<4sBIIQ',magic,mode,a,b,n))
    f.write(m.fp.read(a+b))
    f.write(frame(v))
    for k,(_,_,sh) in m.parts.items():
        data=raw(m,k)
        if num=='s' and not compact and k.startswith('emb'):
            j=(8*sh[1] if k=='emb0' else 0)+8*sh[0]+4
            data=data[:j]+np.ones(sh[1],dtype='<f2').tobytes()+data[j:]
        if k in sel:data=(folder/(num+'pooled'+k.split('.')[2]+'.bin')).read_bytes()
        meta=json.dumps([k,sh],separators=(',',':')).encode()
        f.write(struct.pack('<BHI',int(k in sel),len(meta),len(data))+meta+data)
 assert 8*out.stat().st_size<=2.5*m.params
 with out.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
 print(out.name,out.stat().st_size,8*out.stat().st_size/m.params,digest,flush=True)
 return digest
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('folder',type=Path);p.add_argument('num',choices=['s','b']);p.add_argument('tag')
 p.add_argument('out',type=Path)
 build(**vars(p.parse_args()))
