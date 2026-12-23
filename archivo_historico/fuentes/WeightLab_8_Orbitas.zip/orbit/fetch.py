"""Public and pinned snapshots. Run in the directory containing fetch.log and corpus.sha256."""
from pathlib import Path
import hashlib,sys,urllib.request as U,shutil
repositories={'s':'HuggingFaceTB/SmolLM2-360M','q':'Qwen/Qwen2.5-0.5B'}
rev={};expected={}
for line in Path('fetch.log').read_text().splitlines():
    f,*info=line.split()
    if len(info)==1:rev[f]=info[0]
    else:expected[f]=info[-1]
for line in Path('corpus.sha256').read_text().splitlines():
    sha,name=line.split();expected[name]=sha
def check(path):
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=expected[str(path)]:raise ValueError('checksum error '+str(path))
    print('OK',path,flush=True)
def get(rel,url):
    path=Path(rel)
    path.parent.mkdir(exist_ok=True,parents=True)
    if not path.exists():
        temp=path.with_suffix('.part')
        with U.urlopen('https://huggingface.co/'+url,timeout=300) as a,temp.open('wb') as b:
            shutil.copyfileobj(a,b,1<<20)
        with temp.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=expected[rel]:raise ValueError(rel)
        temp.replace(path)
    check(path)
def data():
    import pyarrow.parquet as pq
    for part in ['test','validation']:
        local='corpus/wikitext-'+part
        get(local+'.parquet','datasets/Salesforce/wikitext/resolve/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-2-raw-v1/'+part+'-00000-of-00001.parquet')
        dest=Path(local+'.txt')
        text=pq.read_table(local+'.parquet',columns=['text']).column(0).to_pylist()
        dest.write_bytes(('\n\n'.join(text)).encode('utf-8'));check(dest)
if __name__=='__main__':
    for m in sys.argv[1:] or ['data','s','q']:
        if m=='data':data();continue
        for f in ('config.json','tokenizer.json','model.safetensors'):
            get(m+'/'+f,repositories[m]+'/resolve/'+rev[m]+'/'+f)
        Path(m+'/revision').write_text(rev[m])
