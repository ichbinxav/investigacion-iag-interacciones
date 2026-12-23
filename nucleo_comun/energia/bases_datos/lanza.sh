#!/bin/zsh
# uso, desde esta carpeta: ../../turno.sh ./lanza.sh comprueba|prueba|prueba2
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -c 'import signal,runpy,sys;signal.alarm(60);runpy.run_path(sys.argv[1]+".py",run_name="__main__")' $1 > $1.log 2>&1
