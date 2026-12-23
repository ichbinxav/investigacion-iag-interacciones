set -eu
sha256sum -c protocol.sha256
sha256sum -c lock.sha256
for t in dev compare test erase extra; do python run.py "$t" > "$t.log"; done
python summarize.py > summary.log
