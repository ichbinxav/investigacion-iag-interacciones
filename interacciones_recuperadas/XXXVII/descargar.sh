set -eu
mkdir -p data
for i in $(seq 0 38);do f=$(printf '%04d.json' "$i");curl -fsSL "https://raw.githubusercontent.com/bltrobin/Bolite-New-Energy-EV-Charging-Session-Analysis-Dataset/main/data/$f" -o "data/$f";done
