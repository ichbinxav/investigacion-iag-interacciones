from tokenizers import Tokenizer
from pathlib import Path
import numpy as np,re,hashlib
tok=Tokenizer.from_file('tokenizer.json');ids=[]
p=Path('wikitext-test.txt')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='696cca6b65a171b0a358a4be6732cdfdf2dd6164a32e20fd70e3c13fc4dfae83'
for seg in re.split(r'(?<=\S)(?= *\n)',p.read_text()):ids.extend(tok.encode(seg).ids)
a=np.linspace(0,len(ids)-129,64,dtype=int)
b=(a[:-1]+7*a[1:])//8
for z in [a]+[((8-k)*a[:-1]+k*a[1:])//8 for k in (1,2,3,4,5,6)]:
 assert abs(z[:,None]-b).min()>=129
np.save('new8.npy',np.array([ids[i:i+129] for i in b]))
np.save('starts.npy',b);print(len(ids),len(b))
q=(a[:-1]+15*a[1:])//16
for z in [a]+[((8-k)*a[:-1]+k*a[1:])//8 for k in range(1,8)]:
 assert abs(z[:,None]-q).min()>=129
r=np.array([ids[i:i+129] for i in q])
np.save('starts15.npy',q);np.save('last70.npy',r);np.save('last1000.npy',r[::4])
