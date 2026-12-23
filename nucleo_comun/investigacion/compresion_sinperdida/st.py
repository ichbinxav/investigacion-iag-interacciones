import json,struct,numpy as np
W="/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/"
DT={'F16':np.uint16,'BF16':np.uint16,'I32':np.int32,'F32':np.float32}
class ST:
    def __init__(s,p):
        s.m=np.memmap(p,np.uint8,'r');n=struct.unpack('<Q',bytes(s.m[:8]))[0]
        s.h=json.loads(bytes(s.m[8:8+n]));s.b=8+n;s.h.pop('__metadata__',None)
    def raw(s,k):
        i=s.h[k];a,b=i['data_offsets'];return np.frombuffer(s.m,DT[i['dtype']],count=(b-a)//np.dtype(DT[i['dtype']]).itemsize,offset=s.b+a).reshape(i['shape'])
    def size(s,k): a,b=s.h[k]['data_offsets'];return b-a
GPTQ=W+'controles/gptq/model.safetensors';AWQ=W+'controles/awq/model.safetensors';ORI=W+'model/model.safetensors'
def nib(p):  # int32 -> 8 nibbles, ultimo eje
    p=p.view(np.uint32) if p.flags.c_contiguous else p.astype(np.uint32)
    return ((p[...,None]>>(4*np.arange(8,dtype=np.uint32)))&15).astype(np.uint8)
def q_gptq(f,t):
    p=f.raw(t+'.qweight');n=nib(p);return n.transpose(0,2,1).reshape(p.shape[0]*8,p.shape[1])   # [entrada, salida]
ORD=[0,2,4,6,1,3,5,7] # orden AWQ gemm: nibble j -> columna; se verifica en a_inventario
def q_awq(f,t):
    p=f.raw(t+'.qweight');n=nib(p);return n[...,[0,4,1,5,2,6,3,7]].reshape(p.shape[0],-1)
def z_awq(f,t):
    p=f.raw(t+'.qzeros');n=nib(p);return n[...,[0,4,1,5,2,6,3,7]].reshape(p.shape[0],-1)
MODS=['mlp.down_proj','mlp.gate_proj','mlp.up_proj','self_attn.q_proj','self_attn.k_proj','self_attn.v_proj','self_attn.o_proj']
def bf(a): return (a.astype(np.uint32)<<16).view(np.float32)
