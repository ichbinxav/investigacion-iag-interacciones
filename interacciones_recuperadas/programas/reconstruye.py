# Reconstruye los ZIP originales de Interacciones XXXIV-XLII y XLIV a partir del mapa del traspaso y comprueba la huella de cada archivo
import zipfile,os,re,csv,io,sys,hashlib,collections
z=zipfile.ZipFile(os.path.expanduser('~/Downloads/CAMBRA_CODIGO_E_INFORMES_PARA_CLAUDE_2026-12-23.zip'));p='CAMBRA_Traspaso_Claude_2026-12-23/';D=os.path.realpath(sys.argv[1]);LIM=3_000_000
h=None;ok=collections.Counter();mal=collections.Counter();om=collections.defaultdict(list)
for r in csv.reader(io.TextIOWrapper(z.open(p+'02_FUENTES/MAPA_ARCHIVOS.csv'),encoding='utf-8-sig')):
    if h is None:h=r;continue
    d=dict(zip(h,r));m=re.search(r'Interacciones_(XXXIV|XXXV|XXXVI|XXXVII|XXXVIII|XXXIX|XL|XLI|XLII|XLIV)\.zip!(.+)$',d['logical_path'])
    if not m:continue
    k,n=m.groups();dst=os.path.realpath(os.path.join(D,k,n.replace('!','__')))
    if not dst.startswith(D+os.sep) or os.path.exists(dst):continue
    if not d['stored_path'] or int(d['size_bytes'] or 0)>LIM:om[k].append(n+' '+d['size_bytes']+' '+d['status']);continue
    try:b=z.read(p+d['stored_path'])
    except KeyError:om[k].append(n+' '+d['size_bytes']+' no viene en esta edicion');continue
    if hashlib.sha256(b).hexdigest()!=d['sha256']:mal[k]+=1;continue
    os.makedirs(os.path.dirname(dst),exist_ok=True);open(dst,'wb').write(b);ok[k]+=1
print('bien',dict(ok),'huella distinta',dict(mal));
for k,v in om.items():print('omitidos',k,len(v),v[:6])
