import json,numpy as np
B='/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/'
# potencia con el examen YA abierto de compensacion_05B/resultados (no el de textos nuevos)
S=B+'compensacion_05B/resultados/sellado/';L={k:np.load(S+k+'.npy') for k in('orig','compn2','comp3','compn3','compn4','comp4','gptq4')}
for a,b in(('compn3','comp3'),('compn4','comp4'),('compn3','gptq4'),('compn4','orig'),('compn3','orig'),('compn2','orig')):
  d=L[a]-L[b];print(a,b,'dln %+.4f sd %.4f | ee con 512 ventanas de 256: %.5f'%(d.mean(),d.std(ddof=1),d.std(ddof=1)/512**.5))
Q=json.load(open(B+'rondas_05B/controles.json'))['medidas'];m=np.array([abs(v[0]) for v in Q.values()]);s=np.array([v[1] for v in Q.values()]);i=m>1e-3
c=np.polyfit(np.log(m[i]),np.log(s[i]),1);print('sondas viejas: ee ~ efecto^%.2f'%c[0]);
for n,k in(('grupo de 48',48),('matriz de 168',168)):
  x=.0708*.75/k;print(n,'efecto medio 3->4 con comps %.5f'%x,'ee previsto 64 ventanas (perdida) %.5f'%np.exp(np.polyval(c,np.log(x))),'razon %.2f'%(np.exp(np.polyval(c,np.log(x)))/x))
from tokenizers import Tokenizer
C='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/'
T=Tokenizer.from_file(C+'model/tokenizer.json')
tk=lambda s:np.array(T.encode('\n\n'.join(json.loads(l)['text'] for l in open(C+f'data/{s}.jsonl') if l.strip()),add_special_tokens=False).ids,dtype=np.int64)
t=tk('test');n=len(t)//257;V=t[:n*257].reshape(n,257);cal=np.load(B+'compensacion_05B/ids_cal.npy').astype('i8');print('test: fichas',len(t),'ventanas de 257',n,'| cal',cal.shape)
gr=lambda A:{v[j:j+24].tobytes() for v in A for j in range(len(v)-23)}
g=gr(cal);print('ventanas de test con alguna secuencia de 24 fichas en cal:',sum(bool(gr([v])&g) for v in V))
import resource;print('RSS MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)
