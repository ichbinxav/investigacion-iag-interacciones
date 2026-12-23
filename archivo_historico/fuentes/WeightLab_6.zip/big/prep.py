import os,sys,hashlib
import numpy as np
from pathlib import Path
from tokenizers import Tokenizer
for m in sys.argv[1:]:
 tok=Tokenizer.from_file(m+'/tokenizer.json')
 for part,start,count in [('cal',0,24),('dev',32,8),('test',64,32)]:
    path=Path(os.environ.get('CORPUS','corpus'))/('wikitext-'+('test' if part=='test' else 'validation')+'.txt')
    ix=tok.encode(path.read_text()[:350000],add_special_tokens=False).ids
    out=np.array(ix[start*256:(start+count)*256],dtype=np.int32).reshape(count,256)
    print(m,part,hashlib.sha256(out.tobytes()).hexdigest())
    np.save(m+'/'+part+'.npy',out)
