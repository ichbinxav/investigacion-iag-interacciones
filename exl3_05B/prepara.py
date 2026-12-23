"""Rehace en memoria las 250 filas x 2048 de la calibracion por defecto de EXL3 (calibration_data.py) y arma el examen. Guarda solo fichas."""
import random,json,pickle,hashlib,pathlib,urllib.request as U,numpy as np,torch
from tokenizers import Tokenizer
from concurrent.futures import ThreadPoolExecutor
A=pathlib.Path(__file__).resolve().parent;B=A.parent;CAM='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/'
T=Tokenizer.from_file(CAM+'tokenizer.json');T.no_truncation();cfg=json.load(open(CAM+'config.json'));BOS=cfg['bos_token_id'];EOS=cfg['eos_token_id'];VOC=1+max(T.get_vocab_size()-1,max(T.get_added_tokens_decoder()))
print('bos',BOS,'eos',EOS,'vocabulario',VOC)
g=lambda f:U.urlopen(U.Request('https://raw.githubusercontent.com/turboderp-org/exllamav3/c18e9b40bed1d2bd9c30fbbc0ba0eeb19b4fbda1/exllamav3/conversion/standard_cal_data/'+f+'.utf8',headers={'User-Agent':'python'}),timeout=60).read()
N=('c4','code','multilingual','technical','wiki','tiny');X=dict(zip(N,ThreadPoolExecutor(6).map(g,N)));print({k:(len(v),hashlib.sha256(v).hexdigest()[:16]) for k,v in X.items()});X={k:v.decode('utf8').replace('\r\n','\n') for k,v in X.items()}
enc=lambda s:T.encode(s,add_special_tokens=False).ids
def art(a,rows,col):
 R=[];f=[];i=0
 while len(R)<rows:
  s=len(R)%2==0;f=(f+([BOS] if s else [])+enc(a[i])+([EOS] if s else []))[:col]
  if len(f)==col:R.append(f);f=[]
  i+=1
 return R
def lineas(t,r,c):a=[x for x in t.split('\n') if not x.isspace()];random.seed(0);random.shuffle(a);return art(a,r,c)
def crudo(t,r,c):i=enc(t);return [i[k*c:k*c+c] for k in range(r)]
def wiki(t,r,c):a=[x[x.find('\n')+1:] for x in t.split('</doc>\n')];return art([x for x in a if len(x)>50],r,c)
def tiny(t,r,c):return art([x.strip() for x in t.split('<|endoftext|>')],r,c)
C=[];cu={}
for n,w,f in(('c4',20,lineas),('code',20,crudo),('multilingual',10,lineas),('technical',10,crudo),('wiki',50,wiki),('tiny',5,tiny)):k=max(1,int(w/135*250));C+=f(X[n],k,2048);cu[n]=k
k=250-len(C);torch.manual_seed(0);C+=[torch.randint(0,VOC,(1,2048),dtype=torch.long)[0].tolist() for _ in range(k)];cu['azar']=k
C=np.array(C,'i4');assert C.shape==(250,2048);np.save(A/'ids_cal.npy',C);print('calibracion',C.shape,cu)
gr=lambda v:(lambda v:{v[j:j+24].tobytes() for j in range(len(v)-23)})(np.asarray(v,'i8'))
G=set().union(*map(gr,C),*[gr(enc(p)) for t in X.values() for p in(t.split('</doc>\n') if '</doc>\n' in t else [t])]);print('secuencias de 24 en los textos de EXL3',len(G))
class Seg(pickle.Unpickler):
 def find_class(s,m,n):raise pickle.UnpicklingError(m+'.'+n)
rd=lambda f:Seg(open(B/'combinado_05B'/f,'rb')).load()
D=B/'compensacion_05B/textos_nuevos';ct=np.load(D/'ids_cal.npy');ab=np.load(D/'ids_nuevos.npy');J=json.load(open(D/'textos.json'))
Gt=set().union(*map(gr,ct));Ge=set().union(*map(gr,ab));I=[];M=[]
for l in('en','es','zh'):
 v=[x for x in rd(f'calib.{l}.pkl') if len(x['ids'])>=257];n0=len(v);v=[x for x in v if not gr(x['ids'])&Gt and not gr(x['ids'])&Ge];n1=len(v);v=[x for x in v if not gr(x['ids'][:257])&G];print(l,'con 257 fichas',n0,'libres',n1,'sin solape con EXL3',len(v))
 for x in v:I.append(x['ids'][:257]);M.append(dict(parte='examen',idioma=l,pageid=x['pageid']))
no=0
for x,j in zip(ab,J):
 if j['parte']=='noticias':
  if gr(x[:257])&G:no+=1;continue
  I.append(list(x[:257]));M.append(dict(parte='noticias',idioma=j['idioma'],sha=j['sha256']))
print('noticias quitadas por solape',no)
I=np.array(I,'i4');np.save(A/'ids_examen.npy',I);json.dump(M,open(A/'textos.json','w'));np.save(A/'ids_ensayo.npy',ct[160:224,:257].astype('i4'));print('examen',I.shape,'pares repetidos',len(I)-len({v.tobytes() for v in I}))
for f in('ids_cal','ids_examen','ids_ensayo'):print(f,hashlib.sha256(open(A/(f+'.npy'),'rb').read()).hexdigest())
