#!/bin/zsh
PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
perl -e 'alarm 28; exec @ARGV' $PY calendario3.py > calendario3.txt 2>&1; echo "salida $?" >> calendario3.txt
perl -e 'alarm 28; exec @ARGV' $PY robots_A.py > robots_A.txt 2>&1; echo "salida $?" >> robots_A.txt
