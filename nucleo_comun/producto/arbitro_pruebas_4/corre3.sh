#!/bin/zsh
perl -e 'alarm 28; exec @ARGV' /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python calendario3.py > calendario3.txt 2>&1; echo "salida $?" >> calendario3.txt
