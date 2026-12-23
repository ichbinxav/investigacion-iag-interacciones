set -eu
g++ -std=c++17 -shared -fPIC -O3 -march=native -ffast-math -fopenmp kernel.cpp -o kernel.so
python rates.py
python source.py > download.log &
fetcher=$!
python lab.py > lab.log
wait "$fetcher"
python score.py > score.log
python summarize.py
python isolate.py > isolate.log
python drift.py
