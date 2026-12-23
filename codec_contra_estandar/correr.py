"""Lanzador aislado del banco. Uso:
    python -I correr.py <dir_decisivo> <dir_lib> <orden y argumentos del banco...>
"""
import os
import sys

RAIZ, LIB = sys.argv[1], sys.argv[2]
sys.path.insert(0, RAIZ)
sys.path.insert(0, LIB)
os.environ["DECISIVO_LIB"] = LIB
os.chdir(RAIZ)

from banco.cli import main  # noqa: E402

main(sys.argv[3:])
