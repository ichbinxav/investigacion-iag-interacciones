"""Numerical invariance and artifact checks for the experiment."""
from orbit import *
from lexicon import lex
from tokenizers import Tokenizer
def symmetry():
 m=Model(70,'pkg25');rng=np.random.default_rng(8149);arr=[]
 for j in range(6):
    k=f'gpt_neox.layers.{j}.mlp.dense_';sh,b=read(m,k+'h_to_4h.weight')
    p=rng.permutation(sh[0])
    U=unpack(sh,b);V=unpack(sh,permute_up(b,sh,p))
    assert np.array_equal(U[p],V)
    W=m.weight(k+'4h_to_h.weight');bias=m.weight(k+'h_to_4h.bias')
    x=rng.normal(size=(4,512))
    def act(y):return .5*y*(1+erf(y/2**.5))
    a=act(x@U.T+bias)@W.T;v=act(x@V.T+bias[p])@W[:,p].T
    delta=np.linalg.norm(a-v)/np.linalg.norm(a)
    assert delta<1e-12
    arr.append(float(delta))
 return arr
def vocab():
 B,M,C=lex();bad=[];true=Tokenizer.from_file('tokenizer.json')
 for i,b in enumerate(B):
    try:b.decode('utf-8')
    except UnicodeDecodeError:bad.append(i)
 assert set(bad)==set(np.flatnonzero((M>0)|C)) and not ((M>0)&C).any()
 assert np.array_equal(np.bincount(M),[49895,380,24,5]) and C.sum()==75
 assert all((M[x[:,:-1]]==0).all() for x in map(np.load,['last70.npy','last1000.npy']))
 return dict(end=int((M>0).sum()),start=int(C.sum()),union=len(bad),tokens=true.get_vocab_size())
def verify(n,tag):
 m=Model(n,tag);s=json.load(open(str(n)+'_'+tag+'_size.json'))
 with open(m.path,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==s['sha256']
 assert m.total==s['N'] and m.bytes==s['bytes'] and m.bytes*8<=2.5*m.total
 assert json.loads(read(m,'_config')[1])['hidden_size']==m.dim
 assert hashlib.sha256(lzma.decompress(read(m,'_tokenizer')[1])).hexdigest()=='c24618a1b3e6a38167beff1c72cffd126c3a66254347304b50547d12c5f25624'
 _,M,C=lex();sizes={}
 for j,(k,mask) in enumerate([('gpt_neox.embed_in.weight',M>0),('embed_out.weight',C)]):
    idx,vals=m.repairs[k];assert np.array_equal(m.mapping[mask],idx)
    assert np.isfinite(vals).all()
    sizes[k]=len(read(m,'_fix'+str(j))[1])
    seen=0
    for i,w in m.stream(k):
        loc=(idx>=i)&(idx<i+len(w))
        if loc.any():assert np.array_equal(w[idx[loc]-i],vals[loc])
        seen+=int(loc.sum())
    assert seen==len(idx)
 return sizes
if __name__=='__main__':
 report=dict(symmetry=symmetry(),vocabulary=vocab())
 for n,tag in [(70,'straight'),(70,'utf'),(1000,'straight'),(1000,'utfc')]:
    if Path(f'{n}_{tag}.bin').exists():report[f'{n}_{tag}']=verify(n,tag)
 json.dump(report,open('checks.json','w'),indent=2);print(report)
