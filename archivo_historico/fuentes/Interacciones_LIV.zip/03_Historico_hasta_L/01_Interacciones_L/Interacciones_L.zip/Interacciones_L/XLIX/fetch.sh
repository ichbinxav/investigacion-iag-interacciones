set -eu
mkdir -p mats
grep -o 'abu-[^"]*mat' tree|xargs -P 5 -I@ curl -fsSL --retry 2 https://raw.githubusercontent.com/sxt1996/Airport-Beach-Urban-ABU/3d62937ee2b7fe1f9471605d19dd92b39a1aa6a1/@ -o mats/@
