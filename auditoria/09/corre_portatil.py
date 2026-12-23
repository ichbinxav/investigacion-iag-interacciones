"""Auditoria 09. Ocho programas de la revision (refutar_1 e iag_q) buscan los originales de IAG-Q en una carpeta temporal que ya no existe.
Este lanzador ejecuta el programa SIN tocarlo, cambiando en memoria esas rutas por las copias que guarda PHI_RECOVERY.
Uso: corre_portatil.py phi/refutar_1/r3_iagq.py q08"""
import os, sys, tempfile
RA=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); C=RA+'/PHI_RECOVERY'
VIEJA='/private/tmp/claude-501/s/366774785156/scratchpad'
with tempfile.TemporaryDirectory() as d:
    o=d+'/phi_zip/PHI_RESEARCH/originals'; os.makedirs(o); os.makedirs(d+'/phi_zip/PHI_RESEARCH/reconstructed')
    for k in ('codigo_python/IAG-Q_originales','resultados_IAG-Q'):
        for f in os.listdir(f'{C}/{k}'): os.symlink(f'{C}/{k}/{f}',f'{o}/{f}')
    os.symlink(C+'/codigo_python/reconstruido_por_ChatGPT/bench.py',d+'/phi_zip/PHI_RESEARCH/reconstructed/bench.py')
    p=os.path.join(RA,sys.argv[1]); t=open(p,encoding='utf8').read(); assert VIEJA in t,'este programa no usa la carpeta temporal'
    sys.argv=[p]+sys.argv[2:]; sys.path.insert(0,os.path.dirname(p)); sys.dont_write_bytecode=True
    exec(compile(t.replace(VIEJA,d),p,'exec'),{'__name__':'__main__','__file__':p})
