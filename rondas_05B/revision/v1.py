import json,struct,math,os,numpy as np,hashlib,collections
W="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/rondas_05B/"
M='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/'
f=open(M+'model.safetensors','rb');h=json.loads(f.read(struct.unpack('<Q',f.read(8))[0]));h.pop('__metadata__',None)
sh={k:v['shape'] for k,v in h.items()}
N=sum(math.prod(s) for s in sh.values());print('params',N)
T={k:s for k,s in sh.items() if len(s)==2 and s[1]%128==0}
fixed=0
for x in os.listdir(M):
    if x.endswith(('.json','.txt','.model','.tiktoken')) or x.startswith('LICENSE'): fixed+=12+len('asset:'+x)+os.path.getsize(M+x)
assets=fixed
fixed+=12+len('format')+len(json.dumps({'format':'WL22-1','mask':15,'group':128,'tile':128,'seed':19,'model':'model'},sort_keys=True))
for k,s in sh.items():
    if k not in T: fixed+=12+len('raw:'+k)+2*math.prod(s)
for k,s in T.items(): fixed+=12+len('scale:'+k)+2*s[1]
print('assets',assets,'fixed',fixed)
def tiles(s): return [min(128,s[0]-i) for i in range(0,s[0],128)]
def size(p):
    t=fixed
    for k,s in T.items():
        r=tiles(s);assert len(r)==len(p[k])
        for j,(R,b) in enumerate(zip(r,p[k])): t+=R*(s[1]//128)*(2+16*b)+1+12+len(f'weight:{k}:{j*128}')
    return t
B=json.load(open(W+'brazos.json'))['brazos']
for k,v in B.items(): print(k,v['bytes'],size(v['bits']),'bpw',round(size(v['bits'])*8/N,4), 'max/min',max(max(x) for x in v['bits'].values()),min(min(x) for x in v['bits'].values()))
F=json.load(open(W+'final.json'));print('final==rondas',F['bits']==B['rondas']['bits'])
for r in (1,3,5): 
    x=json.load(open(W+f'reparto_r{r}.json'));print('r',r,x['bytes'],size(x['bits']))
E='model.embed_tokens.weight'
print('embed igual',all(v['bits'][E]==B['partida']['bits'][E] for v in B.values()), collections.Counter(B['partida']['bits'][E]))
# grupos
def grp(k): 
    if k==E: return None
    a=k.split('.');return f"L{int(a[2]):02d}.{'attn' if 'self_attn' in k else 'mlp'}"
G=collections.defaultdict(list)
for k in T:
    if grp(k):G[grp(k)].append(k)
def mean(p,g):
    a=b=0
    for k in G[g]:
        for R,x in zip(tiles(T[k]),p[k]): a+=R*T[k][1]*x;b+=R*T[k][1]
    return a/b
print('group part senc r1 final ctrl');R1=json.load(open(W+'reparto_r1.json'))['bits']
ch={'attn':[[],[],[]],'mlp':[[],[],[]]}
for g in sorted(G,key=lambda z:(z[4:],z)):
    m=[mean(p,g) for p in (B['partida']['bits'],B['sencillo']['bits'],R1,B['rondas']['bits'],B['una_pasada_medida']['bits'])]
    d=m[3]-m[0]; ch[g[4:]][0 if d>1e-9 else 1 if d<-1e-9 else 2].append((int(g[1:3]),round(d,2)))
    # uniform shift?
    sh_={tuple(sorted({min(6,max(2,b+q))-c for k in G[g] for b,c in zip(B['partida']['bits'][k],B['rondas']['bits'][k])}))==(0,):q for q in range(-4,5)}
    print(g,*[f'{x:.2f}' for x in m],'desplaz_unico',sh_.get(True))
for t in ch: print(t,'suben',ch[t][0],'bajan',ch[t][1],'igual',len(ch[t][2]))
for q in ('partida','rondas'):
    c=collections.Counter();mb=collections.Counter()
    for g in G:
        for k in G[g]:
            for R,x in zip(tiles(T[k]),B[q]['bits'][k]): c[x]+=R*T[k][1]; mb[g[4:]]+=R*T[k][1]//128*16*x
    s=sum(c.values());print(q,{b:round(100*c[b]/s,2) for b in sorted(c)},{a:mb[a]/1e6 for a in mb})
