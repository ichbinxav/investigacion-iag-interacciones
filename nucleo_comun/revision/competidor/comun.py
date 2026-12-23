"""Utilidades del competidor: carga el banco sin tocarlo."""
import os, sys, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); NC = os.path.dirname(os.path.dirname(AQUI))
sys.dont_write_bytecode = True; sys.path.insert(0, NC); os.chdir(NC)
import nucleo as N, banco as B
def topes(n, r, delta=.05):                        # máximo de fallos en n casos que aún cumple la cota
    k = -1
    while N.cota(k + 1, n, delta) <= r: k += 1
    return k
