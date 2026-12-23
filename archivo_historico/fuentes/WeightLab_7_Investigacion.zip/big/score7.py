import os,sys,resource,time,hashlib
from model import *
from codec import Reader
from tokenizers import Tokenizer
def sample():
 if not Path('test7.npy').is_file():
    text=Path('corpus/wikitext-test.txt').read_text()
    assert hashlib.sha256(text.encode()).hexdigest()=='696cca6b65a171b0a358a4be6732cdfdf2dd6164a32e20fd70e3c13fc4dfae83'
    tok=Tokenizer.from_file('tokenizer.json')
    ids=np.array(tok.encode(text[:350000],add_special_tokens=False).ids,dtype=np.int32)
    a=np.linspace(8000,len(ids)-129,24,dtype=int)
    assert min(np.diff(a))>=129
    np.save('test7.npy',np.array([ids[i:i+129] for i in a]))
 return np.load('test7.npy')
def score(root,tag):
 t=sample(); now=time.time()
 if tag=='bf16':m=Source(root)
 else:
    m=Reader(root,tag)
    with open(root+'/'+tag+'.e8','rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
    assert digest==json.load(open(tag+'_size.json'))['sha256']
 h=forward(m,t)
 r=metrics(m,t,h)
 r.update(seconds=time.time()-now,tag=tag,peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 print({k:v for k,v in r.items() if k!='samples'},flush=True)
 json.dump(r,open(tag+'_score.json','w'))
if __name__=='__main__':
 for tag in sys.argv[2:]:score(sys.argv[1],tag)
