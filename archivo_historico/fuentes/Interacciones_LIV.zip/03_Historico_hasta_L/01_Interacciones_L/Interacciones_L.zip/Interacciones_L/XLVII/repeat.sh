set -eu
export OPENBLAS_NUM_THREADS=1
base=https://huggingface.co/datasets/giswqs/EuroSAT_MS/resolve/352d4055946c234e446dc741a0b3b63899c978fb/data
get(){ if [ ! -s "$2" ];then curl --fail --location --retry 2 "$1" -o "$2";fi; }
get "$base/train-00000-of-00005.parquet" train.parquet
get "$base/test-00000-of-00001.parquet" test.parquet
for i in 0 1;do get "$base/validation-0000$i-of-00002.parquet" v$i.parquet;done
for i in train test val;do get "https://huggingface.co/datasets/torchgeo/eurosat/resolve/68508cef507a0dca26a913adda91d5fc60b28d89/eurosat-spatial-$i.txt" "$i.txt";done
get https://raw.githubusercontent.com/ZhangQuan-hub/HyperspectralDatasets/main/Indian_pines_corrected.mat Indian_pines_corrected.mat
sha256sum -c checksums
if [ "${1:-}" = retrain ];then python engine.py;fi
python run.py test v0 v1
python control.py
python limited.py
python verify.py
python matched.py
python external.py
python rare.py
python guard.py
python weighted.py
python joint.py
python audit.py
python spatial.py
python report.py
