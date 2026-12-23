set -eu
g++ -std=c++17 -O3 -march=native -ffast-math -fopenmp -fPIC -shared kernel.cpp -o kernel.so
g++ -O3 -march=native -fopenmp -fPIC -shared gemm.cpp -o gemm.so
for i in 19 20; do g++ -O3 -march=native -ffast-math -shared -fPIC -fopenmp tc$i.cpp -o tc$i.so; done
python download18.py >download18.log
python extra.py >extra.log
python emb19.py >emb19.log
python code20.py >sweep20.txt
python cal20.py >cal20.log
python body20.py >body20.log
python head20.py >head20.log
python fair20.py >fair20.log
python verdict20.py >verdict20.txt
python report20.py >results20.txt
python audit20.py >audit20.txt
python pack20.py WeightLab20.bin >pack20.log
