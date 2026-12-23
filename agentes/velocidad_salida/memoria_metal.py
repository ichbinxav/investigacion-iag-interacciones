import os,sys,subprocess; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from comun import *
for rep in range(3):
    for k in('mix','q5','q6'):
        s=None; b=open(MIX,'rb').read() if k=='mix' else bytes((s:=compartida(k)).buf[:NM[k]]); l=subprocess.run([AQUI+'/mem_metal',k,AQUI+'/nucleo2.metal'],input=b,capture_output=True,check=True).stdout.decode().strip(); print(l,flush=True); open(AQUI+'/memoria_metal.jsonl','a').write(l+'\n')
os._exit(0)
