# Version corregida de agentes/codex_nov_b/inventario.py (solo lectura).
# Dos cambios: (1) no abre credenciales; (2) la huella se calcula por trozos.
import os, hashlib, sys, re
R = sys.argv[1]; out = sys.argv[2]
skip = re.compile(r'^(node_modules|site-packages|\.git|\.venv.*|__pycache__|\.cache|\.pytest_cache|\.mypy_cache|\.ruff_cache)$')
SECRETO = re.compile(r'(^\.env|^auth\.json$|\.pem$|\.key$|^id_rsa|^\.netrc$|credenciales)', re.I)
rows = []; seen = {}
for d, ds, fs in os.walk(R):
    ds[:] = [x for x in ds if not skip.match(x)]
    for f in fs:
        p = os.path.join(d, f)
        if os.path.islink(p): continue
        s = os.path.getsize(p)
        if SECRETO.search(f):
            h = 'NO_LEIDO_CREDENCIAL'          # ni se abre
        else:
            m = hashlib.sha256()
            with open(p, 'rb') as fh:           # por trozos de 1 MiB
                for c in iter(lambda: fh.read(1 << 20), b''): m.update(c)
            h = m.hexdigest()
        rows.append((p, s, h))
rows.sort(key=lambda r: (r[0].count('/'), r[0]))
with open(out, 'w') as o:
    o.write('ruta\tbytes\tsha256_16\tduplicado_de\n')
    for p, s, h in rows:
        dup = seen.get(h, '') if h != 'NO_LEIDO_CREDENCIAL' else ''
        if h != 'NO_LEIDO_CREDENCIAL': seen.setdefault(h, p)
        o.write(f"{p[len(R)+1:]}\t{s}\t{h[:16]}\t{dup[len(R)+1:] if dup else ''}\n")
print(len(rows), len(seen), sum(r[1] for r in rows) / 1e6)
