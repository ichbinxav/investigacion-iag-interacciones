set -eu
(cd 56 && bash descargar.sh)
for n in daily-min-temperatures daily-total-female-births monthly-sunspots; do curl -fsSL "https://raw.githubusercontent.com/jbrownlee/Datasets/master/$n.csv" -o "$n.csv"; done
for n in ascent ecg; do curl -fsSL "https://raw.githubusercontent.com/scipy/dataset-$n/main/$n.dat" -o "$n.dat"; done
curl -fsSL https://raw.githubusercontent.com/scipy/dataset-face/main/face.dat -o face.dat
curl -fsSL https://raw.githubusercontent.com/jbrownlee/Datasets/master/daily-max-temperatures.csv -o max.csv
curl -fsSL https://raw.githubusercontent.com/plotly/datasets/master/2014_apple_stock.csv -o stock.csv
sha256sum -c hashes.txt
