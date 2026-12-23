import os,hashlib,sys,collections,re
R='/Users/xavimartinezcontero/Documents/Codex/2026-11-06'; out=sys.argv[1]
skip=re.compile(r'^(node_modules|site-packages|\.git|\.venv.*|__pycache__|\.cache|\.pytest_cache|\.mypy_cache|\.ruff_cache)$')
rows=[];seen={}
for d,ds,fs in os.walk(R):
    ds[:]=[x for x in ds if not skip.match(x)]
    for f in fs:
        p=os.path.join(d,f)
        if os.path.islink(p): continue
        s=os.path.getsize(p); h=hashlib.sha256(open(p,'rb').read()).hexdigest() if s<2e9 else 'grande'
        rows.append((p,s,h))
rows.sort(key=lambda r:(r[0].count('/'),r[0]))
with open(out,'w') as o:
    o.write('ruta\tbytes\tsha256_16\tduplicado_de\n')
    for p,s,h in rows:
        dup=seen.get(h,''); seen.setdefault(h,p)
        o.write(f"{p[len(R)+1:]}\t{s}\t{h[:16]}\t{dup[len(R)+1:]}\n")
print(len(rows),len(seen),sum(r[1] for r in rows)/1e6)
