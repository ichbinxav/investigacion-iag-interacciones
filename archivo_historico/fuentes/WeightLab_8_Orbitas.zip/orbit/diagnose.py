from model import *
from tokenizers import Tokenizer
def inspect(m,ids):
 states=[]
 def watch(l,x):
    states.append(np.sqrt((x*x).mean(-1)).ravel());return x
 m.adjust=watch
 H=m.hidden(ids);y=ids[:,1:].ravel();y=m.mapping[y] if hasattr(m,'mapping') else y
 r=np.hstack([H@w.T for i,w in m.stream('embed_out.weight')])
 top=r.argmax(1);top=np.argsort(m.mapping)[top] if hasattr(m,'mapping') else top
 return logsumexp(r,1)-r[np.arange(len(y)),y],r.max(1),top,np.array(states).T
if __name__=='__main__':
 tok=Tokenizer.from_file('tokenizer.json');ids=np.load('new8.npy')[:1];data={}
 for tag in ('fp','safe','pkg3','pkg25','joint'):
    m=Model(70,tag)
    l,r,k,v=inspect(m,ids)
    data[tag]=[a.tolist() for a in (l,r,k,v)]
    print(tag,np.round(l.reshape(8,16).mean(1),2),r.max(),l.max(),v.max(0))
    if tag=='joint':
        for i in np.argsort(-l)[:8]:
            print(i,repr(tok.decode([ids[0,i]])),repr(tok.decode([ids[0,i+1]])),repr(tok.decode([k[i]])),round(l[i],2),round(r[i],2),v[i].round(2))
 json.dump(data,open('anomaly.json','w'))
