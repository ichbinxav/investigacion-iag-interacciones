from pathlib import Path
import csv,hashlib
for line in Path('SHA256SUMS').read_text().splitlines():
 h,p=line.split('  ',1)
 assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
def load(p):
 with open(p,encoding='utf-8') as f:return list(csv.DictReader(f))
a=load('XXV/general/maquina.csv')
assert len(a)==1100
b=[r for r in a if r['dataset'].startswith('corn')]
assert sum(int(r['reads']) for r in b)==2434 and sum(int(r['FN'])+int(r['FP']) for r in b)==0
assert sum(int(r['temprana']) for r in b)==7
assert len(load('XXIII/segunda_ronda.csv'))==86
assert sum(int(r['canales']) for r in load('XXV/validacion_motor.csv'))==39975
assert sum(int(r['consultas']) for r in load('XXIV/resumen_excepciones.csv') if r['fuente']=='potencia' and r['metodo']=='margen')==1318
print('Integridad y resultados principales verificados')
