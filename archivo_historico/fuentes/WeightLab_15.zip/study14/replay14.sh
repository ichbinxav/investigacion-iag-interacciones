set -eu
export PYTHONPATH=.
python study14/get14.py > study14/download.log &
fetcher=$!
python study14/run14.py > study14/run.log
wait "$fetcher"
python study14/score14.py > study14/score.log
python study14/stats14.py > study14/stats.txt
