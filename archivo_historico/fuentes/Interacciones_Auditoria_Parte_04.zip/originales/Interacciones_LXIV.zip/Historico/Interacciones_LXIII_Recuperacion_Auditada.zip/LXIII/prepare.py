from inputs import *
import itertools,pyarrow.parquet as pq,sys
d=json.load(open('words.json'))
plan=[[k,enc(p),[w[2] for w in d['words']]] for k,p in d['prefix'].items()]
s=next(itertools.islice(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=100),55,None)).to_pylist()[96]
i,sets=json.loads(open('../LXII/sets.jsonl').readlines()[96]);assert i==5596
docs=[t+'\n'+''.join(body) for t,body in zip(s['context']['title'],s['context']['sentences'])]
for k in ['full','mix']:
 p='<|im_start|>user\nAnswer yes or no.\nQuestion: '+s['question']+'\nContext:\n'+'\n'.join(docs[j] for j in sets[k])+'<|im_end|>\n<|im_start|>assistant\n'
 plan.append(['wiki_'+k,enc(p),[]])
print(s['question'],s['answer'],enc('yes'),enc('no'))
if 'll' in sys.argv:
 plan=[['ll',enc(preamble+json.load(open('compressed.json'))['text']+'\nWord:'),[w[2] for w in d['words'][400:600]]]]
print([(k,len(p),len(w)) for k,p,w in plan])
json.dump(plan,open(('ll' if 'll' in sys.argv else '')+'plan.json','w'))
