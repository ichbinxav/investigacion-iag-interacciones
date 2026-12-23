set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
sha256sum -c protocol.sha256 hold.sha256 transfer.sha256 domain.sha256 hybrid.sha256 external_reader.sha256
sha256sum -c inputs.sha256
for step in retrieval pairs audit hard export controller transfer domain hybrid evaluation grade_external metrics pilot extended analyze rounding_check check
do
 python "$step.py"
done
