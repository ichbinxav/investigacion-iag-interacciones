"""Vuelve a localizar las 75 citas de agentes/contradicciones/casos.csv en CUALQUIER version del
documento auditado y dice en que linea estan hoy. El original (lista.py) comprueba la cita contra el
numero de linea fijo; en cuanto aplicar.py inserta las notas, ese numero deja de valer.
Uso: verifica_citas.py RAIZ [documento]    (por defecto RAIZ/AUDITORIA_WEIGHTLAB.md)"""
import csv, sys, os
raiz = sys.argv[1]
doc = sys.argv[2] if len(sys.argv) > 2 else os.path.join(raiz, 'AUDITORIA_WEIGHTLAB.md')
casos = list(csv.DictReader(open(os.path.join(raiz, 'agentes/contradicciones/casos.csv'), encoding='utf-8')))
L = open(doc, encoding='utf-8').read().split('\n')
enlinea = movidas = perdidas = 0
for c in casos:
    n = int(c['linea']); t = c['texto_actual'].strip()
    donde = [i + 1 for i, l in enumerate(L) if t in l]
    if n <= len(L) and t in L[n - 1]:
        enlinea += 1
    elif donde:
        movidas += 1; print('MOVIDA   linea %5s -> %s  %s' % (n, donde, t[:60]))
    else:
        perdidas += 1; print('PERDIDA  linea %5s (no esta literal en el documento)  %s' % (n, t[:60]))
print('\n%s\ncasos %d | en su linea %d | localizadas en otra linea %d | no localizadas %d'
      % (doc, len(casos), enlinea, movidas, perdidas))
