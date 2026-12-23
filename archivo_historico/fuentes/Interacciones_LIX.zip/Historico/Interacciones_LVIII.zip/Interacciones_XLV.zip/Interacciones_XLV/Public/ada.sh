set -e
cd AdaHSI-main
(cd third_party/cython; CC=gcc CXX=g++ LDSHARED="gcc -shared" python3 setup.py build_ext --inplace)
sed '/from torchvision.utils import make_grid/d' ada_hsi/train.py > ada_hsi/run45.py
PYTHONPATH=/tmp/torch:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 MPLBACKEND=Agg python3 ../ada.py
