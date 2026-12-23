set -eu
python report.py >report.log
python deviations.py >deviations.log
python paired.py >paired.log
python economy.py >economy.log
python calculator.py
python verify.py >verify.log
python -m compileall -q .
