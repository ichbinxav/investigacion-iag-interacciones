import numpy as np,json,pickle,collections
B="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
A=B+'compensacion_05B/textos_nuevos/'
class U(pickle.Unpickler):
  def find_class(s,m,n):
    if (m.split('.')[0],n) in {('numpy','ndarray'),('numpy','dtype'),('numpy','_reconstruct'),('numpy','scalar')}:return super().find_class(m,n)
    raise pickle.UnpicklingError((m,n))
ld=lambda f:U(open(f,'rb')).load()
from tokenizers import Tokenizer
T=Tokenizer.from_file('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/tokenizer.json')
ct=np.load(A+'ids_cal.npy').astype('i8');cw=np.load(B+'compensacion_05B/ids_cal.npy').astype('i8');ex=np.load(A+'ids_nuevos.npy').astype('i8');J=json.load(open(A+'textos.json'))
gr=lambda v,n:{tuple(v[j:j+n]) for j in range(len(v)-n+1)}
EX={l:ld(B+f'combinado_05B/examen.{l}.pkl') for l in('en','es','zh')};CA={l:ld(B+f'combinado_05B/calib.{l}.pkl') for l in('en','es','zh')}
for l in EX:
  e=EX[l];c=CA[l];print(l,'examen',len(e),'creado',min(x['creado'] for x in e),max(x['creado'] for x in e),'calib',len(c),'pageid comunes',len({x['pageid'] for x in e}&{x['pageid'] for x in c}),'titulos',[x['titulo'] for x in e][:12])
  print('   calib titulos',[x['titulo'] for x in c][:8],'pageid calib mediana',int(np.median([x['pageid'] for x in c])),'max',max(x['pageid'] for x in c),'examen min',min(x['pageid'] for x in e))
ids2lang={}
for l in CA:
  for x in CA[l]:
    for n in (0,): ids2lang[tuple(x['ids'][:20])]=(l,x['titulo'])
print('idioma ventanas cal tres (primeras 128):',collections.Counter(ids2lang.get(tuple(v[:20]),('?',))[0] for v in ct[:128]),'160-223',collections.Counter(ids2lang.get(tuple(v[:20]),('?',))[0] for v in ct[160:224]))
for n in(8,16,24):
  gt=set().union(*(gr(v,n) for v in ct[:128]));gw=set().union(*(gr(v,n) for v in cw[:128]))
  ft=np.array([np.mean([g in gt for g in gr(v,n)]) for v in ex]);fw=np.array([np.mean([g in gw for g in gr(v,n)]) for v in ex])
  print('n-gramas',n,'tres: textos con alguno',int((ft>0).sum()),'max %.3f'%ft.max(),'| wiki:',int((fw>0).sum()),'max %.3f'%fw.max())
  if n==8: np.save('ov8.npy',ft)
# solape entre textos de examen
g=[gr(v,16) for v in ex];par=[(i,j,len(g[i]&g[j])) for i in range(270) for j in range(i) if len(g[i]&g[j])>20];print('pares del examen que comparten >20 16-gramas',len(par),[(i,j,k,J[i]['idioma']) for i,j,k in par][:12])
o=np.load(A+'wiki/sellado/orig.npy');I=np.array([x['idioma'] for x in J]);P=np.array([x['parte'] for x in J])
for p in('examen','noticias'):
  for l in('en','es','zh'):
    v=np.exp(o[(P==p)&(I==l)]);print(p,l,'PPL orig cuantiles',np.round(np.percentile(v,[0,5,50,95,100]),2))
k=np.argsort(o)[:6]
for i in k:print(i,P[i],I[i],'PPL %.2f'%np.exp(o[i]),repr(T.decode(ex[i][:60].tolist())[:110]))
# estilo: marcas de WikiText
for n,c in(('wiki',cw[:128]),('tres',ct[:128]),('examen',ex[:180])):
  s=[T.decode(v.tolist()) for v in c];print(n,'fraccion con @-@ / @,@:',np.mean(['@-@' in q or '@,@' in q for q in s]),'con " , ":',np.mean([' , ' in q for q in s]),'con <unk>:',np.mean(['<unk>' in q for q in s]),'con ==:',np.mean(['==' in q for q in s]))
