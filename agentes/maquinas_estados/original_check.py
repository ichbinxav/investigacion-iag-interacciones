import sys,pathlib
A=pathlib.Path(__file__).parent;sys.path[:0]=[str(A),str(A/'original')]
from compact_check import check
