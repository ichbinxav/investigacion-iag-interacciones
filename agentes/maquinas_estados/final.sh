#!/bin/zsh
# un proceso corto por semilla y familia, 6 a la vez
cd "$(dirname "$0")"
for s in 101 102 103 104 105; do for f in perfil ancha tarde una dos; do echo $s $f; done; done | xargs -P 6 -L 1 zsh -c '/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -I mide.py $0 $1 "compacto,compacto-azar,anterior,TTT:Wp+:azar,TTT:Wp:azar,TTT:Wp:lex,TTT:HSI+:azar,TTT:HSI:azar,TTT:W:azar,L*:Wp:azar,L*:HSI:azar,L*:W:azar,TTT:H+:azar" 7 40 > resultados/final_$0_$1.jsonl 2> resultados/err_$0_$1'
