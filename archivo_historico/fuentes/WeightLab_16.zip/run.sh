set -eu
g++ -std=c++17 -shared -fPIC -O3 -march=native -ffast-math -fopenmp kernel.cpp -o kernel.so
python source16.py >download.log &
fetcher=$!
python body16.py >body.log
wait "$fetcher"
python score16.py >score16.log
python check16.py >checks.txt
python isolate16.py >isolate16.log
python stats.py >summary.txt
