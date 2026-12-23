"""One independent portable read per primary model and for the selected patches."""
from variant import build as make_variant
from eval9 import *
import tempfile
root=Path(sys.argv[1])
rows=[]
for num,tag,name in [('s','compact','Qwen05-utf.qo'),('b','utf','Qwen15-utf.qo'),('s','limited',None),('b','pickutf',None),('b','poolutf',None)]:
 with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
    if name is None:
        p=Path(tmp)/'new.qo';make_variant(root,num,tag,p)
    else:p=root/name
    m=Portable(p)
    ids=np.load('test.npy' if num=='s' else 'test7.npy')[:1]
    result=metrics(m,ids,forward(m,ids))
    wanted=json.load(open(num+'_'+tag+'_wiki.json'))['wiki']['samples'][0]
    diff=np.subtract(result['samples'][0],wanted)
    rows.append([num,tag,wanted,result['samples'][0],diff.tolist()])
    print(rows[-1],flush=True)
    assert abs(diff[0])<.0005 and abs(diff[1])<.01
    m.fp.close()
    Path('crosscheck.json').write_text(json.dumps(rows,indent=2))
