#!/bin/sh
# Rehace las cuentas y comprueba los hashes
cd "$(dirname "$0")" && /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -I calculos.py >/dev/null && shasum -a 256 -c SHA256SUMS
