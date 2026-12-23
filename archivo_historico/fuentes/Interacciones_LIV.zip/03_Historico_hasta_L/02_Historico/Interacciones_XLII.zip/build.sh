set -eu
g++ -std=c++17 -O3 -shared -fPIC dp.cpp -o dp.so
for file in exact dp42 risk test42 shuffle summary paired spatial memory;do python3 "$file.py";done
