import ast,io,tokenize,os,json
NC='../../'; o={}
for f in ('nucleo.py','ad_votos.py','ad_documentos.py','ad_selector.py','integraciones/sensores/ad_sensores.py','integraciones/libre/ad_digitos.py'):
    s=open(NC+f).read(); T=ast.parse(s); doc=set()
    for n in ast.walk(T):
        if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef)) and ast.get_docstring(n) is not None: e=n.body[0]; doc|=set(range(e.lineno,e.end_lineno+1))
    L=s.splitlines(); uso=[i for i,l in enumerate(L,1) if l.strip() and not l.strip().startswith('#')]
    o[f]=dict(total=len(L),no_vacias=len(uso),sin_docstring=len([i for i in uso if i not in doc]),sentencias=sum(isinstance(n,ast.stmt) for n in ast.walk(T)),caracteres=len(s))
b=o['nucleo.py']
for f,d in o.items(): print(f,d,{k:round(d[k]/b[k],3) for k in d})
T=ast.parse(open(NC+'integraciones/libre/ad_digitos.py').read())
for n in T.body:
    if hasattr(n,'name'): print(n.name,sum(isinstance(m,ast.stmt) for m in ast.walk(n)))
