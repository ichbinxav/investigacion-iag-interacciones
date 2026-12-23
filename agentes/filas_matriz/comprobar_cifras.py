"""Cada numero anadido por corregir.py debe estar en el informe o los datos de su revision. Uso: python -I comprobar_cifras.py CARPETA_AGENTES"""
import csv,sys,re,glob,os
A=sys.argv[1]; num=lambda s:set(re.findall(r'\d+(?:[.,]\d+)*',s))
txt={d:'\n'.join(open(f,encoding='utf-8',errors='ignore').read() for f in glob.glob(f'{A}/{d}/**/*',recursive=True) if os.path.isfile(f) and f.endswith(('.md','.txt'))) for d in os.listdir(A) if d.startswith('cz_') or d in('refutar_mates',)}
txt['rep']='\n'.join(open(f).read() for f in glob.glob(f'{A}/filas_matriz/repeticiones/*'))
todo=num('\n'.join(txt.values())); red={}
for n in todo:
    try: red.setdefault(round(float(n.replace('.','').replace(',','.')) if ',' in n else float(n)),n)
    except ValueError: pass
falta=[];tot=0
for r in csv.DictReader(open(f'{A}/filas_matriz/CAMBIOS.csv',encoding='utf-8-sig'),delimiter=';'):
    if r['Columna'] in('Estado','Signo'): continue
    for n in sorted(num(r['Después'])-num(r['Antes'])):
        tot+=1
        if n not in todo and n.replace('.','') not in todo and n.replace(',','.') not in todo: falta.append((r['Versión'],r['Columna'][:8],n))
print('numeros nuevos',tot,'sin fuente literal',len(falta))
for x in falta: print(' ',x)
