"""Varias celdas en un proceso. uso: lote.py ETAPA MODELO CARPETA bits:mask ..."""
import sys,subprocess,time,runpy
from pathlib import Path
T=Path(__file__).resolve().parent;et,mo,ca=sys.argv[1:4];cel=sys.argv[4:]
dirs={'orig':T/'out/WeightLab_22_UNIFIED','fix':T/'fix'}
for c in cel:
 v,b,m=c.split(':');out=T/'r'/ca/f'{v}-b{b}-m{m}'
 if (out/'result.json').exists():continue
 sys.argv=['arnes.py',str(dirs[v]/'run_model.py'),str(out),b,m,et,mo]+(['--reference'] if b=='16' else ['--pack','--guarda'])
 print(v,end=' ');runpy.run_path(str(T/'arnes.py'),run_name='__main__')
