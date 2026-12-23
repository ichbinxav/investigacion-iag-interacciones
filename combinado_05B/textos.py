import sys,json,time,hashlib,pickle,os,urllib.request,urllib.error,urllib.parse,numpy as np
from tokenizers import Tokenizer
T=Tokenizer.from_file(sys.argv[1]); usados={(x['idioma'],x['pageid']) for x in json.load(open(sys.argv[2]))}
def api(l,**p):
    u=f'https://{l}.wikipedia.org/w/api.php?'+urllib.parse.urlencode(dict(p,format='json',action='query')); err=None
    for k in range(7):
        try: time.sleep(1); return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'corpus-builder/1.0'}),timeout=30))
        except urllib.error.HTTPError as e: err=e; time.sleep(max(int(e.headers.get('Retry-After') or 0),20*(k+1)))
        except Exception as e: err=e; time.sleep(10*(k+1))
    raise err
enc=lambda s:T.encode(s,add_special_tokens=False).ids
def examen(l):
    g=[];c={}
    while len(g)<60:
        r=api(l,list='recentchanges',rctype='new',rcnamespace=0,rcshow='!redirect',rclimit=500,rcprop='title|sizes|timestamp|ids',**c)
        for x in r['query']['recentchanges']:
            if len(g)>=60: break
            if x['newlen']<5000 or (l,x['pageid']) in usados: continue
            usados.add((l,x['pageid'])); p=next(iter(api(l,prop='extracts',explaintext=1,pageids=x['pageid'])['query']['pages'].values())); s=p.get('extract','').strip(); i=enc(s)
            if len(i)>=513: g.append(dict(idioma=l,pageid=x['pageid'],revid=x['revid'],creado=x['timestamp'],titulo=p['title'],sha256=hashlib.sha256(s.encode()).hexdigest(),ids=i[:513]))
        c={'rccontinue':r['continue']['rccontinue']}
    return g
def calib(l,no):
    g=[]
    while len(g)<150:
        for p in api(l,generator='random',grnnamespace=0,grnlimit=1,prop='extracts',explaintext=1).get('query',{}).get('pages',{}).values():
            i=enc(p.get('extract','').strip())
            if len(i)>=200 and p['pageid'] not in no: no.add(p['pageid']); g.append(dict(idioma=l,pageid=p['pageid'],titulo=p['title'],ids=i[:6000]))
    return g
for l in('en','es','zh'):
    for n in('examen','calib'):
        f=f'{n}.{l}.pkl'
        if os.path.exists(f): continue
        g=examen(l) if n=='examen' else calib(l,{x['pageid'] for x in pickle.load(open(f'examen.{l}.pkl','rb'))}|{q for a,q in usados if a==l}); pickle.dump(g,open(f,'wb')); print(l,n,len(g),sum(len(x['ids']) for x in g),flush=True)
