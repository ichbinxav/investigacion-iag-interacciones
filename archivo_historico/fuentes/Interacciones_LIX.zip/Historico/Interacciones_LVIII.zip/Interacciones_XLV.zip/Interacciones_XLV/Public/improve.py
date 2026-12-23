from pathlib import Path
src=Path('Teoria/six.py').read_text()
src=src.replace('cert(x,6,6)*d','(1+cert(x,6,6))*d').replace('    assert abs(w@cost-v)<1e-8','    v+=d*w.sum();cost=[z+d for z in cost];assert abs(w@cost-v)<1e-8').replace('),D)\n hi=', '),D)+sum(W)*d\n hi=').replace('proofs/n6b6d','surcharge')
exec(src)
