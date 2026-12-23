import sys, os, json, math
B="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
sys.dont_write_bytecode=True
sys.path[:0]=[B+'politicas_contexto',B+'nucleo_comun/investigacion/compresion_sinperdida']
import common, numpy as np
def lee(m):
    a=common.read_lines(common.CAMP+'/'+m+'.jsonl'); b=common.read_lines(B+'politicas_contexto/resultados/'+m+'.jsonl')
    return a if len(a)>=len(b) else b
