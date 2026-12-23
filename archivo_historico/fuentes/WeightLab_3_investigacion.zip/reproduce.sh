set -eu
. ./env.sh
bash setup.sh
bash fetch.sh
python pack.py 70 g4 nf
python pack.py 160 g4 g3 nf
python pack.py 410 g4 l6
python pack.py 410 l8 nf
python budget.py 70 opt g4 0
python budget.py 160 opt g3 3
python budget.py 160 tail g4 0
python budget.py 410 opt l6 2
python budget.py 410 tail l8 2
for n in 70 160 410; do
 python model.py "$n" fp:test g4:test nf:test opt:test
 python check.py "$n"
done
for n in 160 410; do
 python model.py "$n" g4:dev tail:test
 python ablate.py "$n"
done
python model.py 160 tail:dev g3:dev nf:dev fp:dev
python model.py 410 fp:dev
python control.py 70 opt
python model.py 70 optindex:test
python control.py 160 tail
python model.py 160 tailindex:test
python bias.py 70 opt g4
python bias.py 160 tail g4
python summarize.py
python frontier.py
python compare.py
python verify.py
python model.py 160 relaxed:extra g4:extra
python paired.py > pareados.txt
python counts.py > costes.txt
