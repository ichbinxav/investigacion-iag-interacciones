"""Recuenta cifras de LIX y LI desde sus CSV originales (sin extraer)."""
import zipfile,csv,io,os,re
from collections import Counter,defaultdict
z=zipfile.ZipFile(os.path.expanduser('~/Downloads/CAMBRA_CODIGO_E_INFORMES_PARA_CLAUDE_2026-12-23.zip'));p='CAMBRA_Traspaso_Claude_2026-12-23/'
M={d['logical_path']:d for d in csv.DictReader(io.TextIOWrapper(z.open(p+'02_FUENTES/MAPA_ARCHIVOS.csv'),encoding='utf-8-sig'))}
rd=lambda l:z.read(p+M[l]['stored_path']).decode('utf-8-sig')
tab=lambda l:list(csv.DictReader(io.StringIO(rd(l))))

E=tab('Interacciones_LIX.zip!extra.csv');print('LIX extra.csv: resueltos',sum(x['feasible']=='1' for x in E),'de',len(E),'| falsos',sum(x['wrong']=='1' for x in E),'| sin resolver:',Counter((x['k'],x['mode']) for x in E if x['feasible']=='0'))
E=tab('Interacciones_LIX.zip!retry78.csv');print('LIX retry78.csv: resueltos',sum(x['feasible']=='1' for x in E),'de',len(E))
E=tab('Interacciones_LIX.zip!transfer.csv');g=defaultdict(list)
for x in E:g[x['bits'],x['method']].append(float(x['accuracy']))
print('LIX transfer.csv, acierto medio:',{k:round(100*sum(v)/len(v),2) for k,v in g.items()})
print('LI:');print(rd('Interacciones_LI_Economia.zip!LI_summary.csv'))
