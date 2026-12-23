"""Reconstrucción de anexos. No ejecuta archivos extraídos."""
import hashlib
from pathlib import Path
import zipfile
import argparse

root=Path(__file__).resolve().parent
def combinar(prefijo,nombre,huella,dest):
    target=dest/nombre
    h=hashlib.sha256()
    with target.open('xb') as f:
        for path in sorted(root.glob(prefijo+'[0-9][0-9]')):
            b=path.read_bytes()
            h.update(b)
            f.write(b)
    if h.hexdigest()!=huella:
        raise ValueError(f'Fallo de integridad en {target}')
    return target

def extraer(path,dest):
    with zipfile.ZipFile(path) as z:
        nombres=set(z.namelist())
        usados=set()
        for row in z.read('anexo.tsv').decode().splitlines():
            p,s,h=row.split('\t')
            if h not in nombres: continue
            f=(dest/p/s).resolve()
            if not f.is_relative_to(dest.resolve()): raise ValueError(s)
            b=z.read(h)
            if hashlib.sha256(b).hexdigest()!=h:raise ValueError(s)
            f.parent.mkdir(exist_ok=True,parents=True)
            if f.exists():
                if f.read_bytes()!=b:raise ValueError(str(f))
            else:
                with f.open('xb') as out:out.write(b)
            usados.add(h)
        if nombres!=usados|{'anexo.tsv'}:raise ValueError('Contenido sin ruta')
        print(len(usados),'anexos únicos verificados')

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('destino',type=Path)
    d=a.parse_args().destino.resolve()
    d.mkdir(parents=True,exist_ok=False)
    z=combinar('bloque','pruebas.zip','5844c836702379557820eb92b9ecca4f9cdc70f4f36bc4d02a5c504a28697986',d)
    combinar('wl23_','WeightLab_23_Interacciones.zip','7130d060e6d95fc2b67e6b83171fb38c6375bd698201e842299b1aaf4f2d1002',d)
    extraer(z,d/'anexos')
    if (root/'adicional.zip').exists():extraer(root/'adicional.zip',d/'anexos')
