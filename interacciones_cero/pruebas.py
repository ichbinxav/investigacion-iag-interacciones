from pathlib import Path
import numpy as np
import sys,subprocess,json,io,importlib.util,itertools,random
from motor import Certificado,minimo,Reglas,cobertura,refuerzo,cadena_cero,umbral_cero
import wl
here=Path(__file__).resolve().parent
def load(path):
    spec=importlib.util.spec_from_file_location(path.stem,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod

class Catalogo:
    def __init__(self,x):self.x=x
    def especializado(self):
        data=io.StringIO();print(len(self.x),file=data);np.savetxt(data,self.x,fmt='%i')
        lines=subprocess.check_output([here/'pix'],input=data.getvalue(),text=True)
        self.trace=[list(map(int,l.split())) for l in lines.splitlines()]
        k,_,ok,mask=self.trace[-1]
        assert ok and [v[0] for v in self.trace]==list(range(k+1))
        return Certificado(tuple(i for i in range(64) if mask>>i&1),k,'identidad en catálogo cerrado')
    def verifica(self,s):
        return len(np.unique(self.x[:,s],axis=0))==len(np.unique(self.x,axis=0))
def fotos():
    from sklearn.datasets import load_digits
    x=load_digits().data.astype(int)
    a=Catalogo(x);s=minimo(a).seleccion
    book={tuple(z[list(s)]):i for i,z in enumerate(x)}
    restored=x[[book[tuple(row)] for row in x[:,s]]]
    assert np.array_equal(restored,x)
    b=Catalogo(x[:1200]);t=minimo(b).seleccion
    keys=set(map(tuple,x[:1200,t]))
    return dict(n=len(x),pixeles=s,errores=int(np.sum(restored!=x)),busqueda=a.trace,
        primeros_1200=t,colisiones_fuera=sum(tuple(row) in keys for row in x[1200:,t]),
        sin_clave_fuera=sum(tuple(row) not in keys for row in x[1200:,t]))

class Momento:
    def __init__(self,n,S,Q,H,clasifica):
        self.n,self.S,self.Q,self.H,self.clasifica=n,S,Q,H,clasifica
    def especializado(self):
        k=0 if self.clasifica(self.n,self.S,self.Q,self.H)!=2 else self.n-1
        return Certificado(tuple(range(k)),k,'selección fija, simetría con momentos')
    def verifica(self,s):
        return self.n-len(s)<=1 or self.clasifica(self.n,self.S,self.Q,self.H)!=2
    def consulta(self,indices,leer):
        n,S,Q,H=self.n,self.S,self.Q,self.H
        y=[]
        for i in indices:
            if self.clasifica(n,S,Q,H)!=2:break
            v=leer(i);y.append(int(v>=H));n-=1;S-=v;Q-=v*v
        side=self.clasifica(n,S,Q,H)
        if side==2:raise ValueError()
        return y+[side]*n,len(y)

def sensores(root):
    ix=load(root/'minimo.py')
    x=np.load(root/'potencia.npy')
    z=np.load(root/'certificado.npz')
    H=int(z['H']);w=int(z['w'])
    valid=np.ones(int(z['size']),bool);valid[z['gaps']]=False
    total=online=fixed=retro=errors=amb=pos=0
    for j,(n,s,q) in enumerate(zip(z['n'],z['s'],z['q'])):
        n,s,q=map(int,(n,s,q))
        if not n:continue
        obs=Momento(n,s,q,H,ix.classify)
        cert=minimo(obs)
        # El mapa de huecos y los tres resúmenes son información pública.
        ids=np.flatnonzero(valid[j*w:(j+1)*w])+j*w
        y,calls=obs.consulta(cert.seleccion,lambda i:int(x[ids[i]]))
        # Desde aquí, auditoría con acceso a la referencia completa.
        vals=x[ids].astype(int).tolist()
        assert (n,s,q)==(len(vals),sum(vals),sum(v*v for v in vals))
        total+=n;fixed+=cert.inferior;online+=calls;pos+=sum(y)
        if cert.inferior:
            amb+=1;retro+=len(ix.shortest(vals,H))
        errors+=sum(a!=(b>=H) for a,b in zip(y,vals))
    assert np.array_equal(valid,x>=0)
    assert errors==0 and retro==len(z['idx']) and retro<=online<=fixed
    return dict(validos=total,ancho=w,umbral=H,ambiguos=amb,positivos=pos,
        lecturas_plan_fijo=fixed,lecturas_con_parada=online,minimo_a_posteriori=retro,errores=errors)

def controles():
    rng=random.Random(23)
    for _ in range(100):
        n=8
        X=np.array([[rng.randrange(4) for _ in range(n)] for _ in range(8)])
        Y=np.array([[rng.randrange(4) for _ in range(n)] for _ in range(8)])
        p=Reglas(wl.restricciones(X,Y),'control')
        for k in range(n+1):
            valid=False
            for s in itertools.combinations(range(n),k):
                Z=Y.copy();Z[:,list(s)]=X[:,list(s)]
                ok=np.array_equal(Z.argmax(1),X.argmax(1))
                assert ok==p.verifica(s)
                valid|=ok
            if valid:break
        assert minimo(p).inferior==k
    assert minimo(Reglas(list(cobertura([[0,1,2,3],[1,2,3,4]],1)),'V')).inferior==3
    assert cadena_cero([0,5,0,-1])==[1,2,3,4]
    for r in (0,1):
        assert umbral_cero([0,2,3,5],[0,0,1,1],r)==(1,2)
    assert umbral_cero([2,2,3,3],[0,0,1,1],0)==(0,2)
    # Contrastar las dos reducciones especializadas con cláusulas genéricas.
    for n in range(2,9):
        arr=np.array([[rng.randrange(3) for _ in range(8)]+[0]*56 for _ in range(n)])
        diffs=[np.flatnonzero(a!=b).tolist() for a,b in itertools.combinations(arr,2) if np.any(a!=b)]
        assert minimo(Catalogo(arr)).inferior==minimo(Reglas(cobertura(diffs),'V')).inferior
        assert minimo(Reglas(cobertura(itertools.combinations(range(n),2)),'IX')).inferior==n-1
    assert len(refuerzo([0,0,0,1],[],2,1))==6
    for n in range(1,9):
        for bits in itertools.product((0,1),repeat=n):
            # Monomios imprescindibles de VII, comprobados por inversión de signo.
            w=[rng.randint(-1,1) for i in bits]
            def f(x):return sum(a*b*c for a,b,c in zip(w,(1,)+x,x))
            X=list(itertools.product((-1,1),repeat=n))
            assert cadena_cero(w)==[i+1 for i in range(n) if any(f(x)!=f(x[:i]+(-x[i],)+x[i+1:]) for x in X)]
    return dict(matrices=100,cadenas=510)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Se necesitan las aserciones de Python')
    result={'controles':controles(),'imagenes':fotos(),'sensores':sensores(Path(sys.argv[1])),
            'weightlab':wl.prueba(Path(sys.argv[2]).resolve(),here)}
    (here/'resultados.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False))
