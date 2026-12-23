set -eu
export PYTHONPATH=.
python study15/get15.py > study15/download.log &
fetcher=$!
python study15/body.py > study15/body.log
wait "$fetcher"
python study15/start.py > study15/start.log
python study15/fit.py > study15/fit.log
python study15/controls.py > study15/controls.log
python study15/eval15.py > study15/eval.log
python study15/summary.py > study15/summary.txt
