from variant import build
from pathlib import Path
import tempfile,sys,json
root=Path(sys.argv[1])
for num,tag,k in [('s','limited','s_limited_model'),('s','poolutf','s_poolutf_wiki'),('b','pickutf','b_pickutf_wiki'),('b','poolutf','b_poolutf_wiki')]:
 with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
    out=Path(tmp)/f'{num}_{tag}.qo';h=build(root,num,tag,out)
    if Path(k+'.json').exists():expected=json.loads(Path(k+'.json').read_text())['sha256']
    else:expected={'s_poolutf_wiki':'517077e1d9187b87a0a4ab5d0a09a53a8b01717d27ac67759c5da375962896d9','b_pickutf_wiki':'0bf822c2c44d9c528ecbdbdada1d7cfe5a6e3a3e68b8dd03dfe19d2d303ebc2e','b_poolutf_wiki':'792b0437d4a6f4af625c7841666730861d74394b43c11541a9beace77bc21985'}[k]
    assert h==expected
print('4 streams byte-identical')
