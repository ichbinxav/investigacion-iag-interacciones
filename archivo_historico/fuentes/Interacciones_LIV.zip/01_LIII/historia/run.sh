#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=$(pwd)
h=$(mktemp -d)
cp -r "${1:-/mnt/data/repoL}" "$h/history"
cp -r "${2:-/tmp/LI}" "$h/LI"
cp -r "${3:-/tmp/LII}" "$h/LII"
cd "$h/history"
function audit(){
 local name="$1"
 if bash -ec "$2" >"$base/$name.log" 2>&1;then echo "$name ok";else echo "$name error";fi
}
audit XLIV 'cd Teoria;g++ -std=c++17 -O3 -march=native -shared -fPIC check.cpp -o check.so;test -s checked.txt;python verify_game.py >new.txt;diff checked.txt new.txt;wc -l new.txt;python prefix_check.py' &
audit XLV 'g++ -std=c++17 -O3 -march=native -shared -fPIC Teoria/check.cpp -o check.so;cp Public/surcharge*.json .;python Public/verify45.py' &
audit XLVI 'cd XLVI;python summarize.py' &
audit XLVII 'cd XLVII;python audit.py;python verify.py' &
audit XLVIII 'cd XLVIII;cp masks.csv before;cp noise.csv orig;python certify.py;cmp before masks.csv;cmp orig noise.csv;wc -l noise.csv' &
audit XLIX 'cd XLIX;python verify.py' &
audit L 'cd L;python validate.py;python motor.py;python localized.py' &
audit LI 'cd ../LI;cp LI_summary.csv orig;python LI.py;cmp LI_summary.csv orig' &
audit LII 'cd ../LII;python verificar.py;node check.cjs' &
wait
