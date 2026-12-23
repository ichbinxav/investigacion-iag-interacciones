"""Articulos creados despues del modelo: los mas recientes por idioma que lleguen a 513 tokens, sin elegir a mano."""
import sys,json,time,hashlib,urllib.request,urllib.error,urllib.parse,numpy as np
from tokenizers import Tokenizer
from concurrent.futures import ThreadPoolExecutor
T=Tokenizer.from_file(sys.argv[1]); out=sys.argv[2]; Q=dict(en=200,es=100,zh=25,ko=25,ar=25,hi=25)
def api(l,**p):
    u=f'https://{l}.wikipedia.org/w/api.php?'+urllib.parse.urlencode(dict(p,format='json',action='query'))
    for k in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'corpus-builder/1.0'}),timeout=30))
        except urllib.error.HTTPError as e: err=e; time.sleep(max(int(e.headers.get('Retry-After') or 0),20*(k+1)))
        except Exception as e: err=e; time.sleep(10*(k+1))
    raise err
def lang(l):
    got=[];seen=set();c={}
    while len(got)<Q[l]:
        r=api(l,list='recentchanges',rctype='new',rcnamespace=0,rcshow='!redirect',rclimit=500,rcprop='title|sizes|timestamp|ids',**c)
        for x in r['query']['recentchanges']:
            if len(got)>=Q[l]: break
            if x['newlen']<5000 or x['pageid'] in seen: continue
            seen.add(x['pageid']); p=next(iter(api(l,prop='extracts',explaintext=1,pageids=x['pageid'])['query']['pages'].values())); s=p.get('extract','').strip(); i=T.encode(s,add_special_tokens=False).ids
            if len(i)>=513: got.append((l,x['pageid'],x['revid'],x['timestamp'],p['title'],hashlib.sha256(s.encode()).hexdigest(),i[:513]))
            time.sleep(1)
        if 'continue' not in r: break
        c={'rccontinue':r['continue']['rccontinue']}
    return got
import os,pickle
A=[]
for l in Q:
    f=out+'.'+l+'.pkl'
    if not os.path.exists(f): g=lang(l); pickle.dump(g,open(f,'wb')); print(l,len(g),flush=True)
    A+=pickle.load(open(f,'rb'))
np.save(out+'.npy',np.array([a[-1] for a in A],'i4')); json.dump([dict(idioma=a[0],pageid=a[1],revid=a[2],creado=a[3],titulo=a[4],sha256=a[5]) for a in A],open(out+'.json','w'),ensure_ascii=False,indent=0)
import collections; print(collections.Counter(a[0] for a in A)); 
for l in Q: d=sorted(a[3] for a in A if a[0]==l); print(l,d[0],d[-1])
