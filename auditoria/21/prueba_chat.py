"""Uso: py prueba_chat.py carpeta_LXIV. Sin modelo ni red: sustituye sdk, select62 y generation64 por lo minimo
(prompt y supported copiados literalmente) y ejecuta chat64.py tal cual, y con un parche en memoria."""
import sys,types,re,unittest,io
L=sys.argv[1]
def prompt(q,d,j):return 'Answer the question with a short answer.\nQuestion: '+q+'\nContext: '+'\n'.join(d[l] for l in sorted(j))+'\nAnswer:'
def normalize(s):
 s=re.sub(r'[^\w\s]',' ',s.lower());return ' '.join(x for x in s.split() if x not in ('a','an','the'))
def supported(ans,docs):
 a=normalize(ans)
 if a in ('yes','no') or not a:return False
 return any(' '+a+' ' in ' '+normalize(d)+' ' for d in docs)
for n,k in (('sdk',dict(Core=object)),('select62',dict(prompt=prompt)),('generation64',dict(supported=supported))):
    m=types.ModuleType(n);m.__dict__.update(k);sys.modules[n]=m
src=open(L+'/chat64.py').read()
OLD="model='local/FLAN-T5-Small-ONNX',cache=None,selector=None):\n"
assert src.count(OLD)==1
NEW="model=None,cache=None,selector=None):\n  if not model:raise ValueError('hay que decir que modelo es: entra en la clave de la cache')\n"
def carga(s):
    m=types.ModuleType('chat64');exec(compile(s,'chat64','exec'),m.__dict__);return m
class Sel:
    def plan(s,q,t,b,ok):return dict(prompt='short',indices=[0])
def prueba(m,**kw):
    c=m.ExactCache();G=lambda r:lambda p:dict(answer=r,input=9,output=1,margin=9.)
    try:
        A=m.Chat(G('modelo A'),len,cache=c,**kw.get('A',{}));B=m.Chat(G('modelo B'),len,cache=c,**kw.get('B',{}))
    except ValueError as e:return 'rechazado: '+str(e)
    x=dict(scope=('t','acl','v1'));A.ask('q',['T'],['D'],**x);return 'B contesta: '+B.ask('q',['T'],['D'],**x)['answer']
o=carga(src);p=carga(src.replace(OLD,NEW))
print('dos modelos con la misma cache, original :',prueba(o))
print('dos modelos con la misma cache, corregido:',prueba(p),'| con nombre:',prueba(p,A=dict(model='A'),B=dict(model='B')))
n=[]
c=o.Chat(lambda p:(n.append(1),dict(answer='yes',input=5,output=1,margin=99.))[1],len,model='m',selector=Sel())
r=c.ask('Is it?',['T','U'],['D is so','E'],scope=('t','a','v'),mode='adaptive',approved=True,margin_threshold=1.)
print('respuesta "yes" con margen 99 y umbral 1:',r['mode'],'llamadas',len(n))
sys.modules['chat64']=o
t=carga(open(L+'/tests_chat64.py').read().split('if __name__')[0])
r=unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromTestCase(t.Test));print('pruebas originales:',r.testsRun,'fallos',len(r.failures)+len(r.errors))
