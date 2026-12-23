import urllib.request as U,hashlib
from pathlib import Path
src='https://openaipublic.blob.core.windows.net/gpt-2/data/lambada_test.jsonl'
p=Path('lambada.jsonl')
if not p.exists():p.write_bytes(U.urlopen(src,timeout=30).read())
print(hashlib.sha256(p.read_bytes()).hexdigest(),len(p.read_bytes()),p.read_bytes()[:90])
