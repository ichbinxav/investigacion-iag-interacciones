import numpy as np,pandas as pd
def trial(seed,mode,block):
 r=np.random.default_rng(seed); x=np.zeros(256);j=r.choice(256,seed%16,False);x[j]=r.choice([-1,1],seed%16)*r.uniform(80,120,seed%16)
 multi=calls=f=0;bad=set(r.choice(70,4,False));found=set()
 def read(s,phase):
    nonlocal calls,f,multi
    multi+=int(len(s)>1)
    calls+=1
    y=x[s].sum()+r.uniform(-1,1)
    if f<4 and ((mode==1 and calls in bad) or (mode==2 and phase=='search' and abs(y)>1) or (mode==3 and phase=='check' and abs(y)>1) or (mode==4 and phase=='vote')):
        f+=1
        return (0 if abs(y)>1 else 100)
    return y
 def search(s,y,e):
    if abs(y)<=e:return
    if len(s)==1:
        if abs(y)>40:found.add(s[0])
        return
    l,h=np.array_split(s,2);z=read(l,'search')
    search(l,z,1);search(h,y-z,e+1)
 def vote(i):
    a=b=0
    while max(a,b)<5:
        if abs(read([i],'vote'))>40:a+=1
        else:b+=1
    return a==5
 if block==0:
    for i in range(256):
        if abs(read([i],"search"))>40:found.add(i)
 if block==1:
    for i in range(256):
        if vote(i):found.add(i)
    return [calls,0,int(found!=set(j)),len(found)]
 for s in (np.array_split(np.arange(256),256//block) if block else []):search(s,read(s,'search'),1)
 fallback=0
 cache={}
 for stage in range(2):
    for _ in range(10):
        s=np.array(sorted(set(range(256))-found),int);s=s[r.random(len(s))<.5]
        y=read(s,'search')
        if abs(y)>1:search(s,y,1)
    for i in sorted(found):
        if i not in cache:cache[i]=vote(i)
    found={i for i in cache if cache[i]}
    if len(found)==15:break
    s=np.array(sorted(set(range(256))-found))
    if all(abs(read(s[r.random(len(s))<.5],'check'))<=1 for _ in range(25)):break
    fallback+=1
 else:
    for i in s:
        if i not in cache and vote(i):found.add(i)
 return [multi,calls,fallback,int(found!=set(j)),len(found)]
a=pd.DataFrame([[s,m,b,*trial(s,m,b)] for s in range(55000,55160) for m in range(5) for b in [8,16,64,256]],columns='seed mode block multi cost fallback error count'.split())
a.to_csv('simple.csv',index=False);print(a.groupby(['block','mode']).agg({'cost':'mean','fallback':'sum','error':'sum'}))
