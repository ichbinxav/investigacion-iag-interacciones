set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
ln -sfT ../Teoria Teoria
ln -sfT ../Motor Motor
python3 audit.py
python3 selector.py
g++ -std=c++17 -O3 -march=native -shared -fPIC Teoria/check.cpp -o check.so
python3 verify45.py
python3 math45.py
if [ "${1:-}" = public ];then
 python3 retrieve.py
 bash google.sh
 PYTHONPATH=/tmp/pkg:group_testing-master python3 compareOR.py
 PYTHONPATH=/tmp/pkg:group_testing-master python3 sweep.py
 python3 audit.py
 bash ada.sh
 python3 shsi.py
 ln -sfT Rateless-Set-Reconciliation-with-Listing-Guarantees-main/data/blockchain snap
 cp public_test.go riblt-master
 (cd riblt-master && go test -bench=. -benchtime=100ms -count=1 -v)
 PYTHONPATH=$(echo compressed_screening-master/1*/4*/2_running*) python3 numeric.py ridge
 PYTHONPATH=FR-Perturb-main python3 numeric.py fr
 PYTHONPATH=$(echo Rat*main) timeout 90 python3 -u certain.py
fi
