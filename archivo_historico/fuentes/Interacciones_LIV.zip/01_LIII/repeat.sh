#!/bin/bash
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c protocol.sha256 extension.sha256
(cd spectral;python certify.py)
(cd codes;python verify.py)
python Interacciones_LIII_SDK/sdk.py
(cd sparse;bash repeat.sh)
# Datos de CIFAR, SVHN y Fashion descargados según LII/repeat.sh en LII/inputs
(cd Interacciones_LIII_Benchmarks
python blocks.py ../LII/inputs
curl -fsSL https://archive.ics.uci.edu/static/public/224/gas+sensor+array+drift+dataset.zip -o gas.zip
sha256sum -c gas.sha256
python gas.py gas.zip)
# La descarga de los cubos se describe en cave/LEEME.md
(cd cave;python run53.py zips;python check.py)
