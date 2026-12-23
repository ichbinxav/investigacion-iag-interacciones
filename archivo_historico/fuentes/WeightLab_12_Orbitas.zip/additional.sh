set -eu
source setup.sh
until test -s plans12.json; do sleep 8;done
sleep 1
python law12.py >law.log 2>&1
python bound12.py >bound.log 2>&1
until test -s scores12.npz;do sleep 8;done
sleep 1
python statistics12.py >statistics.log 2>&1
test -s factorial12.json || python -u supplemental_runner.py >factorial.log 2>&1
test -s cv12.json || python -u correct12.py >cv.log 2>&1
python more12.py >more.log 2>&1
