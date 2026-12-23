#!/bin/zsh
PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
perl -e 'alarm 25; exec @ARGV' $PY comprueba.py > comprueba.txt 2>&1
echo "salida $?" >> comprueba.txt
perl -e 'alarm 30; exec @ARGV' $PY robots_copia.py > robots.txt 2>&1
echo "salida $?" >> robots.txt
