"""Verifica los originales históricos y reconstruye su disposición en una carpeta nueva."""
import hashlib
from pathlib import Path
import argparse

root=Path(__file__).resolve().parent
def sha(data):
    return hashlib.sha256(data).hexdigest()

def lineas(file):
    for line in (root/file).read_text(encoding='utf8').splitlines():
        yield line.split('\t',4)

def verificar():
    fuentes={}
    for file in ('base.tsv','extra.tsv'):
        for p,s,h,n,info in lineas(file):
            src=root/'fuentes'/p/s
            if sha(src.read_bytes())!=h:
                raise ValueError(str(src))
            fuentes[h]=src
    print(len(fuentes),'contenidos verificados')
    return fuentes

def reconstruir(fuentes,dest,paquete):
    rows=[row for row in lineas('rutas.tsv') if paquete is None or row[0]==paquete]
    if not rows: raise ValueError('Paquete no encontrado')
    dest.mkdir(parents=True,exist_ok=False)
    for p,s,h in rows:
        path=(dest/p/s).resolve()
        if not path.is_relative_to(dest.resolve()): raise ValueError(s)
        path.parent.mkdir(parents=True,exist_ok=True)
        if path.exists() and sha(path.read_bytes())!=h: raise ValueError(str(path))
        path.write_bytes(fuentes[h].read_bytes())
    print(len(rows),'rutas de fuentes y documentación restauradas')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--destino',type=Path)
    parser.add_argument('--paquete')
    args=parser.parse_args()
    fuentes=verificar()
    if args.destino: reconstruir(fuentes,args.destino,args.paquete)
