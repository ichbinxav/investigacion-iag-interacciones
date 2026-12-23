set -eu
g++ -O3 -std=c++17 -fPIC -shared check.cpp -o check.so
python verify_game.py
