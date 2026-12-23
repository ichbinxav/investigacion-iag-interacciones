from orbit import *
from tokenizers import Tokenizer
tok=Tokenizer.from_file('tokenizer.json');ids=np.load('new8.npy')[:1];print(tok.decode(ids[0,48:75].tolist()))
for i in range(56,65):print(i,ids[0,i],tok.id_to_token(ids[0,i]))
m=Model(70,'joint');fp=Model(70,'fp')
def mat(mod,k):
 w=np.vstack([w for i,w in mod.stream(k)])
 return w[mod.mapping] if hasattr(mod,'mapping') else w
def out(mod):
 w=mat(mod,'embed_out.weight');w-=w.mean(0);return w
def top(a,k=6):return np.argsort(-abs(a))[:k]
l=[59,61];y=ids[0,1:][l]
H=fp.hidden(ids)[l];h=m.hidden(ids)[l]
w=out(fp);v=out(m)
u,b=unframe(read(m,'embed_out.weight')[1][1:]);u=np.frombuffer(u,'f')
print('u',np.linalg.norm(u),top(u),u[top(u)])
print('W',top(w.std(0)),w.std(0)[top(w.std(0))]);print('V',top(v.std(0)),v.std(0)[top(v.std(0))])
for i,xx in enumerate((H,h)):
 for j,ww in enumerate((w,v)):
    r=xx@ww.T
    print(i,j,r.max(1),r.min(1),r[np.arange(2),y],logsumexp(r,1)-r[np.arange(2),y])
 for k in range(2):
    a=xx[k];dy=a*(w[y[k]]-v[y[k]])
    print('h',i,k,np.linalg.norm(a),top(a),a[top(a)],'errors',top(dy),dy[top(dy)])
    print('target',y[k],m.mapping[y[k]],'projection',a@u,w[y[k]]@u,v[y[k]]@u)
A=mat(fp,'gpt_neox.embed_in.weight')
for a in [ids[0,l],y]:
 print('emb norms',np.linalg.norm(A[a],axis=1),np.linalg.norm(w[a],axis=1))
print('spectrum out',np.linalg.eigvalsh(w.T@w)[-12:])
