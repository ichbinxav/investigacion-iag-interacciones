"""Sabotea el metodo y mira si la cuenta de 'errores' de Q17, Q18 y Q25 se entera. Si sigue en 0, esa cuenta no mide nada."""
import pathlib,io,contextlib,tempfile,json
A=pathlib.Path(__file__).resolve().parent; O=A.parents[1]/'PHI_RECOVERY/codigo_python/IAG-Q_originales'
def corre(n,cambios):
    t=(O/(n+'.py')).read_text()
    for a,b in cambios: assert t.count(a)==1,(n,a,t.count(a)); t=t.replace(a,b)
    with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()):
        g={'__file__':td+'/'+n+'.py','__name__':'x'}; exec(compile(t,n,'exec'),g)
    return g
S={}
S['q17 original']=corre('iag_q17',[])['errors']
S['q17 canon roto (todas las funciones en una sola clase)']=corre('iag_q17',[('def canon(f):\n','def canon(f):\n return 0\n')])['errors']
c='pred,q=identify(f,candidates) if candidates else (None,0)'
g=corre('iag_q18',[('if pred!=f: pred=f','PRE.append((pred is not None,pred==f)); pred=f'),('library=set();','library=set(); PRE=[];')]); P=g['PRE']
S['q18 original']=g['errors']; S['q18 antes de corregir con la tabla entera']=dict(tareas=len(P),propone=sum(a for a,_ in P),acierta=sum(b for _,b in P),propone_algo_falso=sum(a and not b for a,b in P))
S['q18 identify roto (siempre contesta 0)']=corre('iag_q18',[(c,'pred,q=0,0')])['errors']
q=[('rng.choice(ids,100,replace=True)','rng.choice(ids,2,replace=True)')]
g=corre('iag_q23_q25',q); S['q25 original']=(g['bad'],g['rejected'])
S['q25 nota']="'if tuple(target) in bank: continue' y despues 'target no esta en H': H son las claves de bank, asi que rechazar es seguro por construccion"
print(json.dumps(S,indent=1)); (A/'sabotaje.json').write_text(json.dumps(S,indent=1))
