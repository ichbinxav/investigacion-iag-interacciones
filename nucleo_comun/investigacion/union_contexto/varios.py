"""varios.py R0:1 R0:2 …  -> los seguidos dentro de un mismo turno, en un solo proceso; no repite lo hecho."""
import signal; signal.alarm(0)
import sys, os, runpy
AQ = os.path.dirname(os.path.abspath(__file__))
for x in sys.argv[1:]:
    r, g = x.split(':')
    if not os.path.exists(f'{AQ}/curvas_{r}_{g}.npz'): sys.argv = ['contexto.py', r, g]; runpy.run_path(AQ + '/contexto.py', run_name='__main__')
