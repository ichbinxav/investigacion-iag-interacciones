"""Cross-check separately fetched BF16 ranges against recorded independent checksums."""
from pathlib import Path
import sys
def load(paths):
 d={}
 for p in paths:
    for s in Path(p).read_text().splitlines():
        if s.startswith('range '):
            _,i,a,b,h=s.split()
            key=(int(i),int(a),int(b))
            assert key not in d or d[key]==h
            d[key]=h
 return d
ref=load(['round1.log','round3.log','round4.log'])
x=sorted((a,b) for i,a,b in ref)
assert len(x)==29 and x[0][0]==len(Path('header.bin').read_bytes()) and x[-1][1]==3087467144
assert all(l[1]==r[0] for l,r in zip(x,x[1:]))
if sys.argv[1:]:assert load(sys.argv[1:])==ref
print('29 source ranges cover the full body exactly once after grouping retries')
