"""Comprueba en el ZIP del traspaso que versiones de Interacciones estan y con que huella; y busca cifras. No extrae nada."""
import zipfile,csv,io,re,collections,hashlib,os
z=zipfile.ZipFile(os.path.expanduser('~/Downloads/CAMBRA_CODIGO_E_INFORMES_PARA_CLAUDE_2026-12-23.zip'));p='CAMBRA_Traspaso_Claude_2026-12-23/'
names=set(z.namelist());R=list(csv.DictReader(io.TextIOWrapper(z.open(p+'02_FUENTES/MAPA_ARCHIVOS.csv'),encoding='utf-8-sig')))
rom='X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXIII XXIV XXXIII XLIII XLIV LI LV LVIII LIX'.split()
def ultimo(l):
    m=re.findall(r'Interacciones_([IVXL]+)(?=[^IVXLa-z])',l.split('/03_')[0] if 0 else l);return m[-1] if m else None
for k in rom:
    ok=mal=no=0
    for d in R:
        if ultimo(d['logical_path'])!=k or d['status']!='incluido':continue
        q=p+d['stored_path']
        if not d['stored_path'] or q not in names:no+=1;continue
        if hashlib.sha256(z.read(q)).hexdigest()==d['sha256']:ok+=1
        else:mal+=1
    print(k,'con huella correcta',ok,'| huella distinta',mal,'| en el mapa pero sin copia aqui',no)
pat={'445/450':rb'\b445\b','66,61':rb'66[.,]61','227 y 429':rb'\b227\b.{0,80}\b429\b','joint.py/transfer':rb'joint\.py','sin(4d)':rb'sin\(4|olvido local'}
vis=set()
for d in R:
    q=p+d['stored_path']
    if q in vis or q not in names or not re.search(r'\.(md|txt|log)$',d['stored_path']):continue
    vis.add(q);b=z.read(q)
    for k,r in pat.items():
        for m in list(re.finditer(r,b,re.S))[:2]:print('>>',k,'|',d['logical_path'][-90:],'|',b[max(0,m.start()-110):m.end()+130].decode('utf8','replace').replace('\n',' '))
print('textos mirados',len(vis))
