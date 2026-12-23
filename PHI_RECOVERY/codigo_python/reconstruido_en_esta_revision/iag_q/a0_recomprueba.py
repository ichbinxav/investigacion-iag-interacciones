"""Compara, campo a campo, las salidas reejecutadas con los JSON historicos (sin tiempos)
y ejecuta Q14 junto con Q13 (en la reejecucion entregada Q14 fallo: no encontraba iag_q13).
Los originales no se modifican: se leen como texto y se cambia /mnt/data en memoria."""
import json, sys, types, tempfile, pathlib, re, io, contextlib
R=pathlib.Path('/private/tmp/claude-501/s/366774785156/scratchpad')
O=R/'phi_zip/PHI_RESEARCH/originals'; N=R/'corre/PHI_RESEARCH/results/original_runs'
AQUI=pathlib.Path(__file__).resolve().parent
def difs(a,b,ruta=''):
    if isinstance(a,dict):
        return [x for k in sorted(set(a)|set(b)) if 'seconds' not in k for x in difs(a.get(k),b.get(k),ruta+'/'+str(k))]
    if isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
        return [x for i,(p,q) in enumerate(zip(a,b)) for x in difs(p,q,f'{ruta}[{i}]')]
    return [] if a==b else [(ruta,a,b)]
sal={}
for p in sorted(O.glob('*.py')):
    s=p.stem; h=O/(s+'_results.json'); n=N/(s+'_results.json'); log=json.loads((N/(s+'.log.json')).read_text())
    if log.get('returncode')!=0: e='LA REEJECUCION FALLO: '+log['stderr'].strip().splitlines()[-1]
    elif not h.exists(): e='sin JSON historico: no hay con que comparar'
    else:
        d=difs(json.loads(h.read_text()),json.loads(n.read_text())); e='igual' if not d else d
    sal[s]=e; print(s,'->',e)
# Q13 + Q14 juntos
with tempfile.TemporaryDirectory() as td:
    def carga(nombre):
        m=types.ModuleType(nombre); sys.modules[nombre]=m
        t=(O/(nombre+'.py')).read_text().replace('/mnt/data/',td+'/')
        with contextlib.redirect_stdout(io.StringIO()): exec(compile(t,nombre,'exec'),m.__dict__)
        return m
    carga('iag_q13'); q14=carga('iag_q14')
    h=json.loads((O/'iag_q14_results.json').read_text())
    sal['iag_q14 ejecutado aqui junto a q13']=('igual' if q14.results==h else difs(h,q14.results)); print('Q14 junto a Q13 ->',sal['iag_q14 ejecutado aqui junto a q13'],q14.results)
json.dump(sal,open(AQUI/'salidas/a0.json','w'),indent=1,default=str)
