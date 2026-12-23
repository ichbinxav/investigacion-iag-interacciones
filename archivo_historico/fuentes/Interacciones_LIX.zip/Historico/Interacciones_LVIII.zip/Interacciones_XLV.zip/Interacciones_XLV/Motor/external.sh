set -eu
g++ -std=c++17 -O3 -march=native -ffp-contract=off -fopenmp external.cpp -o external
sha256sum -c freeze_ext.sha256
if curl --max-time 150 -fsSL 'https://data.open-power-system-data.org/time_series/2020-10-06/time_series_60min_singleindex.csv' -o external.csv; then
 src=opsd
else
 curl --max-time 80 -fsSL 'https://raw.githubusercontent.com/robikscube/hourly-energy-consumption/master/PJME_hourly.csv' -o external.csv
 src=pjme
fi
sha256sum external.csv > external.sha256
python3 external.py "$src" > external.log
./external > external_result.csv
python3 eval_ext.py >> external.log
