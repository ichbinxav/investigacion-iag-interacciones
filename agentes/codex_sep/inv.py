import os,hashlib,sys,collections,glob
R='/Users/xavimartinezcontero/Documents/Codex'
SK={'node_modules','site-packages','.git','.venv','venv','__pycache__','.next','.cache','.npm','.pnpm-store','.turbo','.vinext','.wrangler','.pytest_cache','.vite','Pods','DerivedData'}
rows=[];links=[];skipped=collections.Counter()
for b in sorted(glob.glob(R+'/2026-09-*')):
  for d,ds,fs in os.walk(b):
    for x in list(ds):
      if x in SK or 'cache' in x.lower(): skipped[x]+=1; ds.remove(x)
      elif os.path.islink(os.path.join(d,x)): links.append((os.path.join(d,x),os.readlink(os.path.join(d,x))))
    for f in fs:
      p=os.path.join(d,f)
      if os.path.islink(p): links.append((p,os.readlink(p)));continue
      try:
        s=os.path.getsize(p);h=hashlib.sha256()
        if f.startswith('.env') or f=='auth.json' or f.endswith(('.pem','.key')): hh='NOLEIDO:'+p
        else:
          with open(p,'rb') as fh:
            for c in iter(lambda:fh.read(1<<20),b''):h.update(c)
          hh=h.hexdigest()
        rows.append((p[len(R)+1:],s,hh))
      except Exception as e: rows.append((p,-1,'ERR:'+p))
seen={};out=open(sys.argv[1],'w')
for p,s,h in sorted(rows,key=lambda r:(len(r[0]),r[0])):
  dup=seen.get(h,'');seen.setdefault(h,p)
  out.write(f'{s}\t{h[:12]}\t{p}\t{dup}\n')
print(len(rows),len(seen),skipped,len(links))
