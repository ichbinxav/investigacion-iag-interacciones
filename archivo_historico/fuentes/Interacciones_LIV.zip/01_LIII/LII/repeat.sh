#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p inputs
(
cd inputs
download(){
 if [[ ! -s "$1" ]]; then curl --retry 2 -fSL "$2" -o "$1.tmp"; mv "$1.tmp" "$1"; fi
}
download cifar.parquet https://huggingface.co/datasets/uoft-cs/cifar10/resolve/main/plain_text/test-00000-of-00001.parquet
download fashion.gz https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/t10k-images-idx3-ubyte.gz
download svhn.parquet https://huggingface.co/datasets/ufldl-stanford/svhn/resolve/main/cropped_digits/test-00000-of-00001.parquet
download raw.zip https://raw.githubusercontent.com/jcpeterson/cifar-10h/master/data/cifar10h-raw.zip
sha256sum -c ../inputs.sha256
)
sha256sum -c protocolo.sha256
(cd core; sha256sum -c protocolo.sha256; for m in replay recycle contrast simple stress peak; do python -u "$m.py" ../inputs > "$m.replay.log"; done)
(cd datos; for m in lotes rondas frente; do python "$m.py" ../inputs/raw.zip > "$m.replay.log"; done)
(cd localizar/code; for m in evaluate summarize flexible confirmation; do python "$m.py" > "$m.replay.log"; done)
if [[ "${1:-}" == all ]]; then
 (cd glasgow; curl -fSL --retry 2 https://researchdata.gla.ac.uk/1215/2/Dataset_1215.zip -o ../inputs/photons.zip; python run.py ../inputs/photons.zip)
 (cd otra; python run.py; python exact.py)
 (cd externo; mkdir -p ../inputs/cave; while read -r url; do curl -fSL --retry 2 "$url" -o "../inputs/cave/${url##*/}"; done < urls.txt; (cd ../inputs/cave;sha256sum -c ../../externo/archivos.sha256); python cave.py ../inputs/cave)
fi
python verificar.py
