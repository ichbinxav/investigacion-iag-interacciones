set -eu
for n in us-employment sp500; do curl -fsSL "https://raw.githubusercontent.com/vega/vega-datasets/main/data/$n.csv" -o "$n.csv" & done
for n in 2015_06_30_precipitation 2014_us_cities; do curl -fsSL "https://raw.githubusercontent.com/plotly/datasets/master/$n.csv" -o "$n.csv" & done
curl -fsSL https://raw.githubusercontent.com/mwaskom/seaborn-data/master/diamonds.csv -o diamonds.csv &
curl -fsSL https://raw.githubusercontent.com/mwaskom/seaborn-data/master/taxis.csv -o taxis.csv &
curl -fsSL https://raw.githubusercontent.com/mwaskom/seaborn-data/master/planets.csv -o planets.csv &
wait
sha256sum -c hashes.txt
