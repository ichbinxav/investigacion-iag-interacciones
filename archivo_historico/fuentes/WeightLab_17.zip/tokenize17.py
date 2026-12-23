import re,json,functools,numpy as np,sys
t=json.load(open(sys.argv[1]))['model']
vocab=t['vocab'];merges={tuple(s.split()) if isinstance(s,str) else tuple(s):i for i,s in enumerate(t['merges'])}
b=list(range(33,127))+list(range(161,173))+list(range(174,256));code={x:chr(x) for x in b}
for i,x in enumerate(x for x in range(256) if x not in b):code[x]=chr(i+256)
@functools.lru_cache(None)
def encode(w):
 s=[code[x] for x in w.encode()]
 while len(s)>1:
  m,i=min((merges.get((a,b),10**9),j) for j,(a,b) in enumerate(zip(s,s[1:])))
  if m==10**9:break
  s[i:i+2]=[s[i]+s[i+1]]
 return [vocab[x] for x in s]
rx=re.compile(r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\w0-9]?[^\W\d_]+|\d| ?[^\s\w]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+|_")
txt=open(sys.argv[2]).read()[:200000];words=rx.findall(txt);ids=np.array([i for w in words for i in encode(w)],dtype='i')
print(len(ids),ids[:10],np.mean(ids[:6144]==np.load(sys.argv[3]).ravel()))
a=ids[18000:18000+512*33].reshape(512,33);print(a.max(),(a[:,:-1]>=106496).sum());np.save('train.npy',a)
