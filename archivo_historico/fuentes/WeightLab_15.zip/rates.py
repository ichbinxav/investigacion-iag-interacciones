from source import *
N=7615616512
d,m,l,v=3584,18944,28,152064
att=l*(2*d*d+2*512*d)
ff=l*3*m*d
emb=2*v*d
small=N-att-ff-emb
assert small==l*(2*d+d+1024)+d
assert sum(b-a for i,a,b,s in info.values())==5575277568
print('parameters',N,'GPTQ payload',5575277568,'effective',5575277568*8/N)
names=['uniform','geometry','mixed','shared','iter','sparse']
r={}
for j,k in enumerate(names):
 hi=(att+l*8192*d) if j>=2 else 0
 lo=N-small-hi
 c=[0,0,0,l//2*d*2,l*d*4,l*d*4][j]
 size=lo*18//64+hi*50//128+small*2+c+65536
 assert size*8<=N*2.5
 r[k]=dict(bytes=size,bpw=size*8/N,correction=c,params3=hi,params2=lo)
 print(k,r[k])
json.dump(r,open('rates.json','w'),indent=2)
