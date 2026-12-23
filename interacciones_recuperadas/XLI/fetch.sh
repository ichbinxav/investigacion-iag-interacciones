set -eu
for n in seattle-weather stocks; do curl -fsSL "https://raw.githubusercontent.com/vega/vega-datasets/main/data/$n.csv" -o "$n.csv" & done
for n in wind_speed_laurel_nebraska 2016-weather-data-seattle 2011_february_aa_flight_paths; do curl -fsSL "https://raw.githubusercontent.com/plotly/datasets/master/$n.csv" -o "$n.csv" & done
wait
curl -fsSL https://raw.githubusercontent.com/vega/vega-datasets/main/data/flights-200k.json -o flights.json &
wait
sha256sum -c hashes.txt
