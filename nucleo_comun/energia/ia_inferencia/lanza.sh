#!/bin/zsh
cd "${0:A:h}"
exec perl -e 'alarm 540; exec @ARGV' ../../turno.sh perl -e 'alarm 60; exec @ARGV' /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python prueba.py
