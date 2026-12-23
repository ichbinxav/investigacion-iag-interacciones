"""Ejecuta los 23 originales desde PHI_RECOVERY (no desde el temporal borrado), sin tocarlos ni escribir en /mnt/data.
Compara con los JSON guardados. Uso: corre_originales.py q01 q02 ... ; sin argumentos, todos."""
import sys,io,re,json,time,types,pathlib,contextlib,tempfile,warnings
import numpy as np; np.seterr(all='ignore'); warnings.filterwarnings('ignore')
A=pathlib.Path(__file__).resolve().parent; R=A.parents[1]; O=R/'PHI_RECOVERY/codigo_python/IAG-Q_originales'; J=R/'PHI_RECOVERY/resultados_IAG-Q'
def difs(a,b,r=''):
    if isinstance(a,dict) and isinstance(b,dict): return [x for k in sorted(set(a)|set(b)) if 'seconds' not in k for x in difs(a.get(k),b.get(k),r+'/'+str(k))]
    if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)) and len(a)==len(b): return [x for i,(p,q) in enumerate(zip(a,b)) for x in difs(p,q,f'{r}[{i}]')]
    return [] if a==b else [(r,a,b)]
f=A/'corre_originales.json'; S=json.loads(f.read_text()) if f.exists() else {}
with tempfile.TemporaryDirectory() as td:
    def carga(n):
        m=types.ModuleType(n); m.__file__=td+'/'+n+'.py'; sys.modules[n]=m
        exec(compile((O/(n+'.py')).read_text().replace('/mnt/data/',td+'/'),n,'exec'),m.__dict__)
    for p in sorted(O.glob('*.py')):
        n=p.stem
        if sys.argv[1:] and n[4:7] not in sys.argv[1:]: continue
        t=time.time(); b=io.StringIO()
        try:
            with contextlib.redirect_stdout(b):
                if n=='iag_q14' and 'iag_q13' not in sys.modules: carga('iag_q13'); b.truncate(0); b.seek(0)
                carga(n)
            e='funciona'
        except Exception as x: e='FALLA '+repr(x)[:150]
        h=J/(n+'_results.json'); q=pathlib.Path(td)/(n+'_results.json'); d=None
        if h.exists(): d=difs(json.loads(h.read_text()),json.loads(q.read_text())) if q.exists() else 'no escribio'
        S[n]=dict(estado=e,contra_json='sin JSON guardado' if d is None else 'igual' if d==[] else d,seg=round(time.time()-t,1),salida=b.getvalue()[:900] if d is None else ''); print(n,e,S[n]['contra_json'],S[n]['seg'],S[n]['salida'][:600],flush=True); f.write_text(json.dumps(S,indent=1))
