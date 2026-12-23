set -eu
source ./env
bash fetch.sh
curl -fsSL https://researchdata.gla.ac.uk/1215/2/Dataset_1215.zip -o photons.zip
sha256sum -c data.sha256
for job in certify raw sequence calibration optical choose planar bench variant extra allbands fullextra; do python "$job.py";done
python summary.py >summary.log
