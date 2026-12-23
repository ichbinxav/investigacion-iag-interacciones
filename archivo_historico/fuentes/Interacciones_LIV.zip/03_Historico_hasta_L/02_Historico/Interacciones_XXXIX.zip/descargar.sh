set -eu
(cd 56 && bash descargar.sh)
for n in daily-min-temperatures daily-total-female-births monthly-sunspots; do curl -fsSL "https://raw.githubusercontent.com/jbrownlee/Datasets/master/$n.csv" -o "$n.csv"; done
for n in ascent ecg; do curl -fsSL "https://raw.githubusercontent.com/scipy/dataset-$n/main/$n.dat" -o "$n.dat"; done
sha256sum -c hashes.txt
