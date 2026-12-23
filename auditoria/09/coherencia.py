"""Auditoria 09. Recalcula las cifras de phi/INFORME.md desde las salidas guardadas y pone al dia el indice de PHI_RECOVERY (copia nueva; no toca nada)."""
import os,re,csv,json,glob,hashlib
RA=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(RA); lee=lambda f:open(f,encoding='utf8').read()
I=lee('phi/INFORME.md'); mal=0
def c(nom,dice,sale,ok):
    global mal; mal+=not ok; print(('ok ' if ok else 'NO '),nom,'| dice',dice,'| sale',sale)
# bloques
F=lee('PHI_RECOVERY/INFORME_DE_LO_QUE_FALTA.md'); fil=re.findall(r'(?m)^\| (\d+)(?:–(\d+))? \| ([^|]+?) \|',F); n={}
for a,b,e in fil: n[e]=n.get(e,0)+1
c('bloques 6+1/19/13/5 de 44','7/19/13/5',list(n.values()),sorted(n.values())==[5,7,13,19] and len(fil)==44)
P=[json.load(open(f)) for f in sorted(glob.glob('phi/reconstruido/parte_1e-05_*.json'))]; Q=[json.load(open(f)) for f in sorted(glob.glob('phi/reconstruido/parte_0.001_*.json'))]
s=sum(sum(p['ex']) for p in P); N=sum(len(p['ex']) for p in P); c('PHI-150','148 de 200',f'{s} de {N}',(s,N)==(148,200))
c('PHI-152 falsas alarmas','8 en 200.000 (ruido bajo); la fila no da las del ruido alto',(sum(p['falsas'] for p in P),sum(p['falsas'] for p in Q)),sum(p['falsas'] for p in P)==8)
for nom,Z,w in (('poco ruido',P,[(92.5,88),(91.5,89),(90.5,89),(91.5,92)]),('mucho ruido',Q,[(65.5,38.5),(92,59),(92,68.5),(90.5,86)])):
    g=lambda k:[sum(p['extra'][k][j] for p in Z)/2 for j in range(4)]; r=list(zip(g('elegidos'),g('al azar, mismo rango amplio'))); c('PHI-153 '+nom,w,r,all(tuple(map(float,a))==tuple(b) for a,b in zip(w,r)))
j=json.load(open('phi/iag_q/salidas/a3_q13_q14.json')); v=j['q13']['voraz'][0]; f=11.063829787234043; c('Q13 frente a orden fijo','alrededor del 10 %',f'{100*(1-v/f):.1f} %',9<100*(1-v/f)<11)
c('Q14, 4 comprobaciones','95 %',j['q14']['deteccion'][3]['detecta'],abs(j['q14']['deteccion'][3]['detecta']-.95)<.005)
h=lee('phi/comprobacion_final/salida_historia.txt'); a,b=len(re.findall(r'(?m)^ok ',h)),len(re.findall(r'(?m)^NO ',h)); c('historia: "sus cuentas estan bien: 26 cifras"','26 de 26',f'{a} de {a+b}; la otra (PHI-77) es 2,898 cortado a 2,89',b==0)
c('interacciones','3,74 %',f'{100*(1-59975/62305):.2f} %',round(100*(1-59975/62305),2)==3.74)
k=lee('phi/refutar_1/salidas/r3_q22.txt'); c('Q22 deja de compensar','20-25 %','programa: 1,001 al 20 %; el rival de r3_q22.txt ya iba por 0,862',False)
c('435 frente a 500','13 %',"3,6 % si el plan fijo tambien para al quedar una ley (salida_gauss_y_orden_fijo.txt)",False)
r=list(csv.DictReader(open('PHI_RECOVERY/INVENTARIO.csv'))); m=[x['archivo'] for x in r if hashlib.sha256(open('PHI_RECOVERY/'+x['archivo'],'rb').read()).hexdigest()!=x['sha256']]; c('huellas de PHI_RECOVERY',len(r),f'{len(r)-len(m)} cuadran',not m)
print('no cuadran o dicen de mas:',mal)
# indice al dia
B={(3,3):('phi03_frecuencias','no; 6.917 frente a 6.360'),(51,52):('phi51_52_caminos','no; -49,3 % frente a -46,86 %'),(53,55):('phi53_55_orbitas','no; depende de cuanto se repite'),(65,67):('phi65_67_sintetizador','no; -21,2 % frente a -23,50 %'),(68,70):('phi68_70_generaciones','no; +49 a +111 % frente a +141,79 %'),(74,76):('phi074_076_cooperacion','las proporciones si (+25,0 y +10,0 %), los totales no'),(88,91):('phi088_091_cotas','no; -1,5 a -10 % frente a -0,85 %'),(92,94):('phi092_094_adaptativa','no; depende de la cota'),(102,103):('phi102_103_ida_proyecciones','9.300 estados si; 88,44 % no'),(104,107):('phi104_107_cotas_algebraicas','no; 230 o 240 frente a 155 de 600'),(111,113):('phi111_113_reversibilidad','no; 90-95 % frente a 84,36 %'),(130,132):('phi130_132_automatas','no comparable; depende del numero de letras'),(133,135):('phi133_135_dimension','parecida; 16,2 y 14,8 frente a 14 y 12 de 36')}
X=list(csv.DictReader(open('PHI_RECOVERY/INDICE_PHI_001-153.csv'))); K=list(X[0]); no=[x for x in X if x['estado de su bloque'].startswith('No se')]; con=0
for x in X:
    q=int(x['PHI'][4:]); z=next((v for (a,b),v in B.items() if a<=q<=b),None); x['reconstruccion posterior (phi_core/bloques13)']=f'{z[0]}.py' if z else ''; x['sale la cifra']=z[1] if z else ''
    if z: assert os.path.exists(f'phi_core/bloques13/{z[0]}.py') and x in no; con+=1
w=csv.DictWriter(open('auditoria/09/INDICE_PHI_al_dia.csv','w',newline='',encoding='utf8'),list(X[0])); w.writeheader(); w.writerows(X)
print(f'indice: iteraciones "no se puede comprobar" {len(no)}; con reconstruccion citada antes 0, ahora {con}, en {len(B)} bloques')
