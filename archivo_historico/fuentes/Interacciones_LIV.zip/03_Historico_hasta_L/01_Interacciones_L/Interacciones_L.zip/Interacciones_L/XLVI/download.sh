set -eu
fetch(){ if [ ! -s "$1" ];then curl --fail --location --retry 2 -o "$1" "$2";fi; }
site=https://huggingface.co/datasets/giswqs/EuroSAT_MS/resolve/352d4055946c234e446dc741a0b3b63899c978fb/data
fetch test.parquet "$site/test-00000-of-00001.parquet"
fetch train.parquet "$site/train-00000-of-00005.parquet"
fetch Data.zip https://researchdata.gla.ac.uk/1133/1/Data.zip
fetch photons.zip https://researchdata.gla.ac.uk/1215/2/Dataset_1215.zip
fetch secom.zip https://archive.ics.uci.edu/static/public/179/secom.zip
sha256sum -c data.sha256
fetch AdaHSI.zip https://codeload.github.com/bemc22/AdaHSI/zip/ed6fd0bd7c76884f2346751fb29b1ef9d9f4fbd6
unzip -op AdaHSI.zip '*/data/patch_9.mat' > patch_9.mat
