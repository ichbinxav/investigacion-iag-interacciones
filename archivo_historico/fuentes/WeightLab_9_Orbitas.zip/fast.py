from eval9 import *
def fastlayer(m,i,x,L,chunk):
 cfg=m.cfg;eps=cfg['rms_norm_eps'];s=f'model.layers.{i}.'
 a=norm(x,m.get(s+'input_layernorm.weight'),eps)
 a=attention(*m.linear(s+'self_attn.',['q_proj','k_proj','v_proj'],a),cfg,len(x)//L,L)
 x+=m.linear(s+'self_attn.',['o_proj'],a)[0]
 del a
 a=norm(x,m.get(s+'post_attention_layernorm.weight'),eps)
 k=down(i);d,h=m.parts[k][-1]
 if k in m.patch:
    b=getdown(m,k)
    perm=np.frombuffer(b,'<u2',h)
    assert np.array_equal(np.sort(perm),np.arange(h))
    u=memoryview(b)[2*h:];assert u[0]==79
    nb=u[1];u=u[2:];groups=perm.reshape(nb,-1)
 else:
    nb=h//(448 if d==1536 else 256)
    groups=np.arange(h).reshape(nb,-1)
 gate=m.get(s+'mlp.gate_proj.weight')
 up=m.get(s+'mlp.up_proj.weight')
 if k not in m.patch:W=m.get(k)
 z=np.zeros_like(x)
 # Two or four compressed bands together per GEMM
 for j in range(0,nb,3):
    sel=groups[j:j+3];cols=sel.ravel()
    if k in m.patch:
        vs=[]
        for _ in sel:
            f,u=unframe(u);assert f[0]==69
            vs.append(recover(f[1:],(d,groups.shape[1])))
        w=np.concatenate(vs,axis=1);del vs
    else:w=np.ascontiguousarray(W[:,cols])
    for q in range(0,len(a),chunk):
        sl=slice(q,q+chunk)
        g=a[sl]@gate[cols].T
        g*=expit(g)
        g*=a[sl]@up[cols].T
        z[sl]+=g@w.T
        del g
    del w
 if k in m.patch:assert len(u)==0
 x+=z
def selective(m,num):
 # keep all continuation beginnings plus earliest pending bytes, capped at 650 rows
 if num=='s':
    from lexicon import lex
    _,M,S=lex()
    ix=np.sort(np.r_[np.flatnonzero(S),np.flatnonzero((M>0)&(~S))[:650-S.sum()]])
    w=Source(os.environ.get('SMALL_HF','../quad/q')).emb(ix)
    body,_=matrix(w,None,int(w.size*4.45/8),True)
    m.utfdata=frame(ix.astype('<u4').tobytes())+body
    m.utf(m.utfdata)
def version(num,choice):
 if choice=='compact':
    assert num=='s'
    m=config('s','base')
    selective(m,num)
    m.mode=3
    return m
 m=config(num,choice if choice!='limited' else 'pick')
 if choice=='limited':selective(m,num)
 return m
def score(num,choice,which):
 first=time.monotonic();m=version(num,choice)
 start=0
 tag=num+'_'+choice+'_'+which;log=Path(tag+'.json')
 info=size(m)
 print(tag,info,flush=True)
 sets=dict(wiki='test7.npy' if num=='b' else 'test.npy',ud='ud9.npy',check='cal7.npy')
 if which not in sets:sets[which]=which+'.npy'
 toks=np.load(sets[which]);L=toks.shape[1]
 ck=OUT/(tag+'.fast.npz')
 if ck.exists():
    with np.load(ck) as c:
        assert str(c['sha'])==info['sha256']
        x=c['x'];start=int(c['j'])
 else:x=m.emb(toks.ravel())
 for i in range(start,m.cfg['num_hidden_layers']):
    if down(i) in m.patch:
        fastlayer(m,i,x,L,2048)
    else:
        layer(m,i,x,L,512 if num=='b' else 1024)
    if i%4==3:
        print(i+1,round(time.monotonic()-first,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
        if num=='b':
            np.savez(ck.with_suffix('.next.npz'),x=x,j=i+1,sha=info['sha256'])
            ck.with_suffix('.next.npz').replace(ck)
 hh=norm(x,m.get('model.norm.weight'),m.cfg['rms_norm_eps']);del x
 r=metrics(m,toks,hh)
 r.update(seconds=time.monotonic()-first,peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,start=start)
 print(tag,which,r['ppl'],r['acc'],r['seconds'],flush=True)
 info[which]=r
 log.write_text(json.dumps(info))
 if ck.exists():ck.unlink()
if __name__=='__main__':score(*sys.argv[1:])
