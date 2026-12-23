import zipfile,csv,io,collections,os
z=zipfile.ZipFile(os.path.expanduser('~/Downloads/COGNITION_ZERO_H74.zip'))
for n in z.namelist():
    if 'fastquot' in n or n.endswith('report.txt'):print(n,z.getinfo(n).file_size)
for n in z.namelist():
    if n.endswith('fastquot_final.csv'):
        R=list(csv.DictReader(io.StringIO(z.read(n).decode())));print(R[0],len(R));
    if n.endswith('report.txt'):print(z.read(n).decode()[:1800])
print('--- ahorro modo 1 frente a 0, medianas por semilla y rep, luego media')
for ag in('media','mediana'):
  for k in'01':
    s=[]
    for d in sorted({r['dup'] for r in R},key=int):
        c=collections.defaultdict(lambda:collections.defaultdict(list))
        for r in R:
            if r['kind']==k and r['dup']==d and r['mode'] in'01':c[r['mode']][r['seed']].append(float(r['total']))
        import statistics as S;f=S.mean if ag=='media' else S.median
        a,b=[S.mean(f(v) for v in c[m].values()) for m in'01'];s.append((d,round(100*(1-b/a),2)))
    print(ag,'kind',k,s)
