from st import *;import collections
def H(c): c=c[c>0];p=c/c.sum();return -(p*np.log2(p)).sum()
O=ST(ORI);R={}
for nom,p in (('gptq',GPTQ),('awq',AWQ)):
    f=ST(p);c=collections.Counter()
    for k in f.h: c[k.rsplit('.',1)[-1] if 'layers' in k else k]+=f.size(k)
    R[nom]=dict(c);print(nom,len(f.m),dict(c))
    e=f.raw('model.embed_tokens.weight')
    if 'lm_head.weight' in f.h: R[nom+'_cabeza_igual']=bool(np.array_equal(e,f.raw('lm_head.weight')));print('cabeza==embed',R[nom+'_cabeza_igual'])
    o=O.raw('model.embed_tokens.weight')
    fo=bf(o[:20000]).astype(np.float16).view(np.uint16);print('embed==f16(orig bf16) primeras 20000 filas',np.array_equal(fo,e[:20000]))
    if nom=='gptq':
        h=np.bincount(e.ravel(),minlength=65536);v=np.arange(65536);print('H0 valor f16',H(h),'valores distintos',(h>0).sum(),'frac 3 bits bajos=0',h[(v&7)==0].sum()/h.sum())
        ex=np.bincount((v>>10)&31,weights=h,minlength=32);print('H exp f16',H(ex)); print('subnormales',ex[0]/ex.sum())
    t='model.layers.3.self_attn.q_proj';w=bf(O.raw(t+'.weight')).T
    if nom=='gptq':
        q=q_gptq(f,t).astype(np.float32)-8
    else: q=q_awq(f,t).astype(np.float32)-np.repeat(z_awq(f,t),128,0)
    s=np.repeat(f.raw(t+'.scales').view(np.float16).astype(np.float32),128,0)
    print('corr con original',np.corrcoef((q*s).ravel(),w.ravel())[0,1],'err rel',((q*s-w)**2).sum()/(w**2).sum())
    if nom=='gptq':
        z=0;g=0;tot=0
        for l in range(24):
            for m in MODS:
                k=f'model.layers.{l}.{m}';Z=f.raw(k+'.qzeros').view(np.uint32);z+=len(np.unique(Z));zz=np.unique(Z);G=f.raw(k+'.g_idx');g+=np.array_equal(G,np.arange(len(G))//128);tot+=1
        print('qzeros constantes',z,'de',tot,hex(int(zz[0])),'g_idx triviales',g)
json.dump(R,open('inventario.json','w'),indent=1)
