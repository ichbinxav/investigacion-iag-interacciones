#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=$(pwd)
w=$(mktemp -d)
cp -r "${1:-/tmp/LII}" "$w/LII"
data=${2:-/tmp/l2work}
glas=${3:-/tmp/v46/photons.zip}
cd "$w/LII"
(cd "$data";sha256sum -c "$w/LII/inputs.sha256") > "$base/inputs.log"
function test53(){
 if bash -ec "$2" >"$base/$1.log" 2>&1;then echo "$1 ok";else echo "$1 error";fi
}
export data glas
test53 LII_peak 'cd core; cp peak.csv.gz expected.gz;python -u peak.py "$data";cmp <(gzip -dc peak.csv.gz) <(gzip -dc expected.gz)' &
test53 LII_Glasgow 'cd glasgow;python run.py "$glas"' &
test53 LII_CIFAR 'cd datos;python frente.py "$data/raw.zip"' &
wait
