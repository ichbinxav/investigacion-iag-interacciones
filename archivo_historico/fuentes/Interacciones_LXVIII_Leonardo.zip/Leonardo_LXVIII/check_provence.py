"""Conservative static preflight for the locally staged official model source.
Checks expected imports/calls and records hash; not a security sandbox."""
import ast,hashlib,sys
from pathlib import Path
p=Path(sys.argv[1])/'modeling_provence.py';raw=p.read_bytes()
tree=ast.parse(raw,filename=p.name)
allowed={'string','typing','dataclasses','tqdm','warnings','nltk','numpy','torch','transformers'}
for n in ast.walk(tree):
 if isinstance(n,ast.Import):
  assert all(a.name.split('.')[0] in allowed for a in n.names),f'unexpected import {ast.unparse(n)}'
 elif isinstance(n,ast.ImportFrom):
  assert n.level==0 and n.module and n.module.split('.')[0] in allowed,f'unexpected import {ast.unparse(n)}'
 elif isinstance(n,ast.Call):
  f=n.func
  assert not (isinstance(f,ast.Name) and f.id in {'exec','eval','compile','__import__','open','input'}),f'unexpected call {ast.unparse(f)}'
  assert not (isinstance(f,ast.Attribute) and f.attr in {'download','system','popen','urlopen','urlretrieve','load_state_dict_from_url'}),f'unexpected call {ast.unparse(f)}'
print('Provence static preflight OK',hashlib.sha256(raw).hexdigest())
