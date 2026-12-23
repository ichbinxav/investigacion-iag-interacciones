set -eu
source ./env
for k in fp safe v4c a3 b3 b25;do python evaluate5.py "$k";done
