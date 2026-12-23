set -eu
g++ -std=c++17 -O3 -fPIC -shared dp.cpp -o dp.so
python3 checkxl.py
python3 limit.py
python3 weighted.py
python3 hybrid.py
python3 main.py
python3 more.py
python3 experiment.py
