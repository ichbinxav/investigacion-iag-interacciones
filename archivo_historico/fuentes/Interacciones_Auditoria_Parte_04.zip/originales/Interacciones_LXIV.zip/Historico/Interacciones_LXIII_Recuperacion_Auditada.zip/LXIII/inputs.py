from lex import *
from pathlib import Path
demo=['terrible','excellent','ugly','beautiful','loss','win','awful','great','disaster','delight','failure','success','cruel','kind','dirty','clean','hate','love','bad','good','sad','happy','pain','joy']
preamble='Classify the sentiment of each English word. Append + for positive or - for negative.\n'
def make():
 words=dataset()
 pool=[sorted(w for w,x in words.items() if x==v and w not in demo and len(enc(' '+w))==1) for v in [0,1]]
 print('pool',list(map(len,pool)))
 rng=random.Random(6301);chosen=sum([rng.sample(p,1000) for p in pool],[]);rng.shuffle(chosen)
 examples=['Word: '+w+('-' if i%2==0 else '+') for i,w in enumerate(demo)]
 variants={k:preamble+''.join(x+'\n' for x in examples[-n:])+ 'Word:' for k,n in [('full',24),('short',6)]}
 variants['zero']=preamble+'Word:'
 print({m:len(enc(p)) for m,p in variants.items()})
 for p in variants.values():
    for w in chosen:assert enc(p+' '+w)==enc(p)+enc(' '+w)
 json.dump(dict(prefix=variants,examples=examples,words=[[w,words[w],enc(' '+w)[0]] for w in chosen]),open('words.json','w'))
if __name__=='__main__':make()
