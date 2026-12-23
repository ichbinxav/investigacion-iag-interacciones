set -eu
source setup.sh
until test -s bank/analysis/x28.npy && test -f "$R11/packed/hready";do sleep 6;done
test -s bank/analysis/fisher12.json || FISHER_THREADS=4 python -u fisher12.py >fisher.log 2>&1
test -s features12.npz || python -u metrics12.py >metrics.log 2>&1
test -s plans12.json || python -u choose12.py >choose.log 2>&1
test -s manifest12.json || python -u eval12.py >eval.log 2>&1
test -s scores12.npz || python -u score12.py >score.log 2>&1
