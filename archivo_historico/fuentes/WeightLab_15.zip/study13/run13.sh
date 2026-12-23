set -eu
export PYTHONPATH=.
for f in probe protect context sweep residual check;do python study13/$f.py;done
