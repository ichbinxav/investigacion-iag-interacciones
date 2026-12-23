set -eu
g++ -std=c++17 -O3 -fPIC -shared dp.cpp -o dp.so
python3 verify.py
python3 spatial.py
python3 bench.py
python3 analyze.py
python3 cost.py
python3 bandit.py > bandit.log
cmp results.csv results2.csv
