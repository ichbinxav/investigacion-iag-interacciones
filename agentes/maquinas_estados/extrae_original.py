"""Copia literalmente los modulos del apendice del traspaso. No los ejecuta."""
import re,sys,hashlib,pathlib
aqui=pathlib.Path(__file__).parent
t=(aqui.parent.parent/'cognition_zero'/'COGNITION_ZERO_Traspaso_Maestro.md').read_text()
t=t[t.index('## Apéndice de código reproducible'):]
for n,c in re.findall(r'### (\w+\.py)\s+```python\n(.*?)```',t,re.S):
    (aqui/'original'/n).write_text(c);print(n,len(c),hashlib.sha256(c.encode()).hexdigest())
