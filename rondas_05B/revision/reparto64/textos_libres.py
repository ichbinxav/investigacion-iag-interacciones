import pickle,numpy as np,collections
B='/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/'
class U(pickle.Unpickler):
  def find_class(s,m,n):
    if m.split('.')[0] in('numpy','collections','_codecs','builtins') and n not in('eval','exec','getattr','__import__'):return super().find_class(m,n)
    raise pickle.UnpicklingError((m,n))
from tokenizers import Tokenizer
T=Tokenizer.from_file('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/tokenizer.json')
cal=np.load(B+'compensacion_05B/textos_nuevos/ids_cal.npy').astype('i8');ex=np.load(B+'compensacion_05B/textos_nuevos/ids_nuevos.npy').astype('i8')
gr=lambda v:{v[j:j+24].tobytes() for j in range(len(v)-23)}
gc=set().union(*map(gr,cal));ge=set().union(*map(gr,ex));print('cal tres',cal.shape,'examen',ex.shape)
for l in('en','es','zh'):
  o=U(open(B+f'combinado_05B/calib.{l}.pkl','rb')).load();print(l,type(o).__name__,len(o),end=' ')
  if isinstance(o,dict):print(list(o)[:5]);o=list(o.values())
  I=[np.asarray(x['ids'],dtype='i8') for x in o]
  for n in(257,513):
    lar=[v[:n] for v in I if len(v)>=n];lib=[v for v in lar if not(gr(v)&gc) and not(gr(v)&ge)];print('| >=%d fichas'%n,len(lar),'libres',len(lib),end=' ')
  print()
R={l:set().union(*(gr(np.asarray(x['ids'],dtype='i8')) for x in U(open(B+f'combinado_05B/calib.{l}.pkl','rb')).load())) for l in('en','es','zh')}
ln=[next((l for l in R if gr(v)&R[l]),'?') for v in cal]
for n,a,b in(('Hessiana',0,128),('128-159',128,160),('ensayo 160-223',160,224)):print(n,collections.Counter(ln[a:b]))
import json;J=[json.load(open(B+'compensacion_05B/textos_nuevos/'+p)) for p in('wiki/comps3.json','tres/comps3.json')];ks=list(J[0]['err']);r=np.array([J[1]['err'][k][1]/J[0]['err'][k][1] for k in ks]);print('error rel. tres/wiki: mediana %.2f [%.2f %.2f]'%(np.median(r),r.min(),r.max()))
