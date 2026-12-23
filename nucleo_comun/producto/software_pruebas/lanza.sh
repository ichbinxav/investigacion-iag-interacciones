#!/bin/zsh
# desarrollo y, si acaba bien, examen (una sola vez)
P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
$P -W ignore prueba.py 0 8 desarrollo.jsonl && [ ! -e examen.jsonl ] && $P -W ignore prueba.py 1 30 examen.jsonl desarrollo.jsonl
