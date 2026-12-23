import json,argparse,hashlib
from pathlib import Path
from datasets import load_dataset
p=argparse.ArgumentParser();p.add_argument('out');p.add_argument('--revision',required=True,help='Pinned dataset commit hash');a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
d=load_dataset('Salesforce/wikitext','wikitext-2-raw-v1',revision=a.revision);seen=set();meta={}
for split,source in [('cal','train'),('dev','validation'),('test','test')]:
 f=out/(split+'.jsonl');n=0
 with f.open('w') as w:
  for row in d[source]:
   t=row['text'].strip();h=hashlib.sha256(t.encode()).hexdigest()
   if not t or h in seen:continue
   seen.add(h);w.write(json.dumps({'text':t},ensure_ascii=False)+'\n');n+=1
 meta[split]={'rows':n,'sha256':hashlib.file_digest(f.open('rb'),'sha256').hexdigest()}
(out/'manifest.json').write_text(json.dumps({'revision':a.revision,'splits':meta},indent=2))
