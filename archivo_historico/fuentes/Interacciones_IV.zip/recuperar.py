from pathlib import Path
import numpy as np,subprocess,tempfile
p=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as t:
    d=Path(t)
    subprocess.run(['g++','-std=c++17','-O3','-march=native',str(p/'prefijos.cpp'),'-o',str(d/'recover')],check=True)
    for tag in ['cal','test']:
        A=np.load(p/'resultados'/f'caminos_{tag}.npz')['path'].ravel()
        (d/'data.txt').write_text(''.join(f'{int(x)}\n' for x in A))
        subprocess.run([str(d/'recover'),str(d/'data.txt'),'64',str(p/'resultados'/(tag+'_'))],check=True)
