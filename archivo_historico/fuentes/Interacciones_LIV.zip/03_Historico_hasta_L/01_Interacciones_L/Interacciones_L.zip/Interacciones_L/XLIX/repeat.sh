set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
curl -fsSL https://archive.ics.uci.edu/static/public/224/gas+sensor+array+drift+dataset.zip -o gas.zip
curl -fsSL https://raw.githubusercontent.com/scipy/dataset-ecg/main/ecg.dat -o ecg.dat
bash fetch.sh
sha256sum -c data.sha256
python stress.py >stress.log
python real.py >real.log 2>&1
python neural.py >neural.log 2>&1
python risk.py >risk.log
python blind.py >blind.log
python controller.py
python verify.py >audit.log
g++ -O3 -std=c++17 schedule.cpp -o schedule
./schedule >schedule.csv
