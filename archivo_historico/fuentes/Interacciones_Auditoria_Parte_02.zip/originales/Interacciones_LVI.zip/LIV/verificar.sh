set -eu
g++ -O3 -march=native fast.cpp -o buscar
for s in 4 6 8
do
 ./buscar "$s" > "replay$s.txt"
 diff "new$s.log" "replay$s.txt"
done
python verify.py
python certify.py
