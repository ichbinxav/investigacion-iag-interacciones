from fetch11 import *
known.update({s[1]:s[2] for line in open('fetch.log') if (s:=line.split())[0]=='verified'})
assert len(known)==264
def grab(t):
 block(t)
 key=t[-1]
 assert hashlib.file_digest(open(src/key,'rb'),'sha256').hexdigest()==known[key]
 return key
if __name__=='__main__':
 with cf.ThreadPoolExecutor(9) as ex:
  work={}
  for l in [-1,28,*range(28)]:
   ts=[emb(j,l==28) for j in range(19)] if l in (-1,28) else list(spans(l))
   work[l]=[ex.submit(grab,t) for t in ts]
  for l,tasks in work.items():
   for t in tasks:t.result()
   (src/f'ready{l}').touch()
   print('OK',l,flush=True)
