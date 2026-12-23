set -eu
g++ -std=c++17 -O3 -march=native -ffast-math -fopenmp -fPIC -shared kernel.cpp -o kernel.so
g++ -O3 -march=native -fopenmp -fPIC -shared gemm.cpp -o gemm.so
g++ -O3 -march=native -ffast-math -shared -fPIC -fopenmp tc19.cpp -o tc19.so
python download18.py >download18.log
python extra.py >extra.log
python emb19.py >emb19.log
python code19.py
python body19.py >body19.log
python head19.py >head19.log
python awfetch.py >awfetch.log &
p=$!
python awscore.py >awscore.log
wait "$p"
python compare19.py >results19.txt
python pack19.py >pack19.log
python audit19.py >audit19.txt
