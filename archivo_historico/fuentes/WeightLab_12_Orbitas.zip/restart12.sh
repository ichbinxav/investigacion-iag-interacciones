set -eu
source setup.sh
for attempt in 1 2 3;do
 if test -s manifest12.json; then break; fi
 until awk '/MemAvailable:/{exit ($2<3700000)}' /proc/meminfo; do sleep 8;done
 echo "Restart $attempt" >>eval.log
 if python -u eval12.py >>eval.log 2>&1; then break; fi
 sleep 6
done
test -s manifest12.json
test -s scores12.npz || python -u score12.py >score.log 2>&1
