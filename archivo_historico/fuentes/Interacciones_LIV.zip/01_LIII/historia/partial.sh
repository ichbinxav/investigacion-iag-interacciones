set -eu
cp partial.py "$(pwd)/partial.tmp"
s=$(mktemp -d)
cp -r "${1:-/tmp/LII}/core" "$s/core"
mv partial.tmp "$s/core/partial.py"
cd "$s/core"
python partial.py "${2:-/tmp/l2work}"
