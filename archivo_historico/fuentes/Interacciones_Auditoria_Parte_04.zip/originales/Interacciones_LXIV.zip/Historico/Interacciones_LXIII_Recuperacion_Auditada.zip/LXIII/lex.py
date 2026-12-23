from tokenizers import Tokenizer
from zipfile import ZipFile
from collections import Counter
import re,random,json
t=Tokenizer.from_file('/tmp/q63tok').compile()
def enc(s):return t.encode(s,add_special_tokens=False).ids
def dataset():
 z=ZipFile('/tmp/lex63.zip')
 def words(s):return {w for w in z.read('opinion_lexicon/'+s+'-words.txt').decode().splitlines() if re.fullmatch('[a-z]+',w)}
 p=words('positive');n=words('negative')
 return {v:int(v in p) for v in sorted(p^n)}
if __name__=='__main__':
 W=dataset()
 for l in ['',' ']:
    print(l,Counter((len(enc(l+w)),v) for w,v in W.items()))
 for s in ['+','-',' yes',' no','yes','no',' positive',' negative']:print(s,enc(s))
