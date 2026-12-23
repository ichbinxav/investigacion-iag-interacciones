"""Idiomas que no entran en la calibracion (20 articulos nuevos de Wikipedia cada uno) y codigo Python instalado en este Mac (20 archivos)."""
import sys,os,json,time,glob,random,hashlib,pickle,urllib.request,urllib.error,urllib.parse
from tokenizers import Tokenizer
T=Tokenizer.from_file(sys.argv[1]); enc=lambda s:T.encode(s,add_special_tokens=False).ids; os.chdir(os.path.dirname(os.path.abspath(__file__)))
def api(l,**p):
    u=f'https://{l}.wikipedia.org/w/api.php?'+urllib.parse.urlencode(dict(p,format='json',action='query')); err=None
    for k in range(7):
        try: time.sleep(3); return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'corpus-builder/1.0'}),timeout=30))
        except urllib.error.HTTPError as e: err=e; time.sleep(max(int(e.headers.get('Retry-After') or 0),20*(k+1)))
        except Exception as e: err=e; time.sleep(10*(k+1))
    raise err
F=sorted(f for f in glob.glob(os.path.dirname(os.__file__)+'/**/*.py',recursive=True) if 8000<os.path.getsize(f)<200000 and '/test' not in f and 'site-packages' not in f); random.Random(28).shuffle(F); g=[]
for f in F:
    s=open(f,errors='ignore').read(); i=enc(s)
    if len(i)>=1537 and len(g)<20: g.append(dict(idioma='codigo',pageid=os.path.basename(f),titulo=os.path.basename(f),sha256=hashlib.sha256(s.encode()).hexdigest(),ids=i[1024:1537]))
assert len(g)==20; pickle.dump(g,open('examen.codigo.pkl','wb')); print('codigo',len(g),flush=True)
for l in('fr','de','ja','ru'):
    f=f'examen.{l}.pkl'
    if os.path.exists(f): continue
    g,c,vis=[],{},set()
    while len(g)<20:
        r=api(l,list='recentchanges',rctype='new',rcnamespace=0,rcshow='!redirect',rclimit=500,rcprop='title|sizes|timestamp|ids',**c)
        for x in r['query']['recentchanges']:
            if len(g)>=20: break
            if x['newlen']<5000 or x['pageid'] in vis: continue
            vis.add(x['pageid']); p=next(iter(api(l,prop='extracts',explaintext=1,pageids=x['pageid'])['query']['pages'].values())); s=p.get('extract','').strip(); i=enc(s)
            if len(i)>=513: g.append(dict(idioma=l,pageid=x['pageid'],creado=x['timestamp'],titulo=p['title'],sha256=hashlib.sha256(s.encode()).hexdigest(),ids=i[:513]))
        if 'continue' not in r: break
        c={'rccontinue':r['continue']['rccontinue']}
    assert len(g)==20,(l,len(g)); pickle.dump(g,open(f,'wb')); print(l,len(g),flush=True)
