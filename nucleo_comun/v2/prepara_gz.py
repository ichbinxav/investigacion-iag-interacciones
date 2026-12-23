"""Prepara los datos nuevos SIN mirar resultados: solo formato, recuentos y reparto. Uso: python -I prepara_datos.py carpeta_datos_nuevos"""
import sys, json, hashlib, numpy as np, pyarrow.parquet as pq
D = sys.argv[1]
t = pq.read_table(D + '/galaxy_zoo/gz_decals_volunteers_1_and_2.parquet'); c = t.column_names
q = 'smooth-or-featured_'; cols = [q + 'smooth', q + 'featured-or-disk', q + 'artifact']
print('galaxias', t.num_rows, '| columnas', len(c), '| tiene aviso de tamaño:', 'wrong_size_warning' in c)
v = np.array([t[k].to_numpy(zero_copy_only=False) for k in cols]).T; tot = t[q + 'total-votes'].to_numpy(zero_copy_only=False); ids = t['iauname'].to_pylist(); av = t['wrong_size_warning'].to_numpy(zero_copy_only=False)
print('recuentos enteros:', bool(np.all(v == np.round(v))), '| suman el total:', bool(np.all(v.sum(1) == tot)), '| ids únicos:', len(set(ids)) == len(ids))
print('votos por galaxia: mín', int(tot.min()), 'p10', int(np.quantile(tot, .1)), 'mediana', int(np.median(tot)), 'máx', int(tot.max()), '| con aviso', int(np.sum(av == True)))
h = np.array([int(hashlib.sha256(('nucleo-v2-20261223-' + str(i)).encode()).hexdigest(), 16) % 2 for i in ids])
for nom, m in (('desarrollo', h == 0), ('examen', h == 1)):
    np.savez_compressed(f'{D}/galaxy_zoo/{nom}.npz', ids=np.array(ids)[m], votos=v[m].astype(np.int16), aviso=(av[m] == True)); print(' ', nom, int(m.sum()))
