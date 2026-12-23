# Fase 2: modelo entero capa a capa (CPU float32 por defecto), vocabulario sin comprimir. Un brazo por trabajo. Uso: fase2.py brazo split ini n
import sys,time,json,pathlib,resource; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'lib'))
from comun import *; import torch, vq, metodos as mt
from safetensors import safe_open
from transformers import AutoConfig, AutoTokenizer
from transformers.models.qwen2 import modeling_qwen2 as Q
brazo,split,ini,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); sal=V/f'out/diag_{split}_{ini}_{n}_{brazo}_{sys.argv[6]}_{sys.argv[7]}.json'
if sal.exists(): print('ya hecho'); sys.exit()
torch.set_num_threads(3); torch.set_grad_enabled(False); dev=sys.argv[5] if len(sys.argv)>5 else 'cpu'
TB=dict(np.load(V/'datos/tablas.npz')); dg=np.load(V/'datos/diag.npz'); G=json.load(open(V/'out/gauss.json'))
ST=safe_open(str(MODELO/'model.safetensors'),framework='pt'); TT=torch.float32 if dev=='cpu' else torch.bfloat16
COMP={}
def compartidos(tipo,b): # k_proj y v_proj: diccionarios AQLM comunes a las 24 capas
    ns=[f'model.layers.{l}.self_attn.{tipo}.weight' for l in range(24)];mats=[(vq.f4(ST.get_tensor(x).float().numpy()),dg[x+'|fit'].astype('f4')) for x in ns];t=time.time()
    CB,o,seg,h=mt.aqlm(mats,b,1,it=12,haz=8)
    for x,(c,s),(W,_) in zip(ns,o,mats): COMP[x]=(vq.f4(mt.recon(c,CB,seg,s)),mt.bytes_aqlm(*W.shape,b,1,24))
    print(tipo,'compartido',round(time.time()-t),'s',flush=True)
CAPAS=[int(x) for x in sys.argv[6].split(',')];TIPO=sys.argv[7]
def cuant(nom,W): # -> pesos, bytes
    if int(nom.split('.')[2]) not in CAPAS or TIPO not in nom: return W,W.size*2
    if brazo=='original': return W,W.size*2
    met,b=brazo.rsplit('_b',1);b=int(b)
    if met in('aqlm','aqlmr') or (met=='mixto' and nom.split('.')[4] in ('q_proj','o_proj')):
        if W.shape[0]==128:
            if nom not in COMP: compartidos(nom.split('.')[4],b)
            return COMP[nom]
        hh_=dg[nom+'|fit'].astype('f4');q_=np.sqrt(hh_+1e-12);q_=np.clip(q_/np.median(q_),.25,4)**2
        CB,o,seg,_=mt.aqlm([(W,hh_ if met!='aqlmr' else vq.f4(q_))],b,1,it=10,haz=8,filas_max=896 if W.shape[1]==896 else 300);by=mt.bytes_aqlm(*W.shape,b,1);assert by<=W.size//128*(16*b+2)+2*W.shape[1]
        return vq.f4(mt.recon(o[0][0],CB,seg,o[0][1])),by
    h=dg[nom+'|fit'];sc=np.sqrt(h+1e-12);sc/=max(float(np.median(sc)),1e-8);sc=np.clip(sc,.25,4).astype('f2').astype('f4');X=vq.f4(W*sc)
    if met=='codec': Y=vq.rejilla(X,b,2,1,vq.tabla_tcq(b,2))
    elif met.startswith('rej') or met=='mixto': v={'rej64':6,'rej256':8,'mixto':8}[met];Y=vq.rejilla(X,b,v,1,TB[f'b{b}_v{v}_r1'],cola=1)
    elif met=='e8p': e=[r for r in G if r['b']==b and r['metodo']=='E8P escala fija'][0];Y=vq.e8_grupo(X,b-1,e['rel'],e['sc'])
    else: raise SystemExit('brazo desconocido')
    return Y/sc,W.size//128*(16*b+2)+2*W.shape[1]
cfg=AutoConfig.from_pretrained(MODELO,local_files_only=True);cfg._attn_implementation='sdpa';tok=AutoTokenizer.from_pretrained(MODELO,local_files_only=True)
fv=V/f'datos/vent_{split}_{ini}_{n}.npy'
if not fv.exists():
    if 0: a,sha=ventanas(tok,split,ini,n);np.save(fv,a.astype('i4'));print('ventanas',sha);sys.exit()
    import subprocess;subprocess.run([sys.executable,'-I',__file__,brazo,split,str(ini),str(n),'cpu','tok'],check=True)
ids=np.load(fv).astype('i8');sha=hashlib.sha256(ids.tobytes()).hexdigest();ids=torch.tensor(ids);print(brazo,'ventanas',n,'sha',sha[:12],flush=True)
E=ST.get_tensor('model.embed_tokens.weight').to(dev);X=torch.stack([E[w[:-1].to(dev)].cpu() for w in ids]);pos=torch.arange(256)[None].to(dev)
cs=Q.Qwen2RotaryEmbedding(cfg).to(dev)(X[:1].to(dev).to(TT),pos);mask=torch.full((256,256),torch.finfo(TT).min,dtype=TT).triu(1)[None,None].to(dev);by=0;tc=0;t0=time.time()
for l in range(24):
    with torch.device('meta'): capa=Q.Qwen2DecoderLayer(cfg,l)
    pre=f'model.layers.{l}.';sd={}
    for k in capa.state_dict():
        w=ST.get_tensor(pre+k)
        if w.ndim==2: t=time.time();y,c=cuant(pre+k,vq.f4(w.float().numpy()));by+=c;tc+=time.time()-t;w=torch.from_numpy(np.ascontiguousarray(y))
        else: by+=w.numel()*2
        sd[k]=w.to(TT).to(dev)
    capa.load_state_dict(sd,assign=True);capa.eval()
    for i in range(0,n,8): o=capa(X[i:i+8].to(dev).to(TT),attention_mask=mask,position_embeddings=cs,position_ids=pos);X[i:i+8]=(o[0] if isinstance(o,tuple) else o).cpu().to(X.dtype)
    if l%6==5: print('capa',l,round(time.time()-t0),'s (codificar',round(tc),')',flush=True)
nw=ST.get_tensor('model.norm.weight').to(TT).to(dev);nll=[];norma=Q.Qwen2RMSNorm(896,eps=cfg.rms_norm_eps).to(dev);norma.weight=torch.nn.Parameter(nw)
for i in range(n): u=norma(X[i:i+1].to(dev).to(TT))[0];z=torch.cat([u@E[j:j+16384].to(TT).T for j in range(0,len(E),16384)],1).float();nll.append(float(torch.nn.functional.cross_entropy(z,ids[i,1:].to(dev))))
r=dict(brazo=brazo,split=split,ini=ini,n=n,sha=sha,ppl=float(np.exp(np.mean(nll))),bytes_capas=int(by),nll=nll,seg=round(time.time()-t0),MB=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20));json.dump(r,open(sal,'w'))
print({k:v for k,v in r.items() if k!='nll'})
