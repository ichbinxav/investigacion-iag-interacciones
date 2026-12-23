from common import *
from path11 import names,proj
import shutil
BANK=Path(os.environ.get('B12','bank')).absolute();BANK.mkdir(exist_ok=True,parents=True)
A=BANK/'analysis';A.mkdir(exist_ok=True)
CAP=P*7//16
assert CAP==3331832224
def arrive(name):
 f=src/name
 wait(f)
 while not f.stat().st_size:time.sleep(.4)
 h=hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
 assert h==known[name],name
def vocab12():
 for f in ['config.json','tokenizer_config.json','tokenizer.json','generation_config.json']:
  shutil.copyfile(Path(f) if f=='config.json' else Path('static')/f,out/f)
 for ishead in [False,True]:
  for j in range(19):
   arrive(emb(j,ishead)[-1]);vocab(j,ishead)
  (out/('hready' if ishead else 'eready')).touch()
if __name__=='__main__':vocab12()
