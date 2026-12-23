"""Hace una copia corregida de la matriz (los tres formatos) sin tocar la original. Uso: python -I -B corrige.py RAIZ CARPETA_16 [ZIP_TRASPASO]"""
import sys,json,csv,re,io,zipfile,collections
R,A=sys.argv[1:3];D=json.load(open(R+'/MATRIZ_INTERACCIONES.json',encoding='utf-8'));F=D['filas'];X=D['cruce'];C=json.load(open(A+'/recalculo.json'))
T=open(R+'/MATRIZ_INTERACCIONES.md',encoding='utf-8').read().split('\n');cambios=[]
def pon(i,campo,nuevo):
    if F[i][campo]!=nuevo:cambios.append([i,F[i]['version'],campo,F[i][campo],nuevo]);F[i][campo]=nuevo
esc=lambda s:re.sub(r'\s+',' ',s).strip().replace('|','\\|')
def linea(f):return '| '+' | '.join(esc(x) for x in(f['version'],f['hallazgo'],f['resultado'],f['estado'],f['respaldo'].replace('_',' '),f['signo']))+' |'
clave=lambda f:(f['version'],esc(f['hallazgo']).replace('\\|','/'));pos=collections.defaultdict(list)
for n,l in enumerate(T):
    c=[x.strip() for x in re.split(r'(?<!\\)\|',l)[1:-1]]
    if len(c)==6 and c[3] in('documentado','reproducido','coherente','pendiente','refutado'):pos[c[0],c[1].replace('\\|','/')].append(n)
sitio=[pos[clave(f)] for f in F];assert all(len(s)==1 for s in sitio) and len({s[0] for s in sitio})==len(F)
# 1. filas recalculadas con los archivos recuperados
fu='Recalculado el 23-12-2026 desde los archivos recuperados (auditoria/16/recalcula.py): '
nota={72:'las nueve cifras, contando variant_predictions.csv.',73:'cinco cifras, contando probe_predictions.csv. El 1.022 del clasificador de caracteres no se ha recalculado y x63.npy sigue sin estar.',75:'ahorro, pérdidas y 1 de 20, desde repeat.csv.',
77:'evidencia, tokens, origen acertado y regla de confianza 0,9, desde routes.csv.',80:'todas las medias y repartos con éxito, desde extend.csv.',81:'ahorro y 0 de 30, desde splits.csv (ridge, regla residual).',82:'45,09 % y 9 de 30, desde extend.csv.',83:'las cuatro cifras, desde docs.csv.',84:'todas las cifras, desde qa.csv.',
111:'RMSE con 41 y 11 empates de 12, desde L/greedy.csv.',112:'5 paradas, 3 peores, 33 del oráculo y −30 h, desde LI_summary.csv.',113:'227 fallos en 429 paradas, sumando LI_results.csv. LI ya está recuperada, con código.',115:'ahorro total y por banco, error máximo y cero incumplimientos, desde recycle_summary.csv.',116:'las once cifras, desde result.csv y recycle_summary.csv. Las del conformal ya descuentan la calibración.',117:'omisiones, falsas alarmas, lecturas directas y 16,46 %, desde peak_summary.csv.',119:'56 de 130, 32 de 80 y el mejor caso, desde glasgow/summary.csv.',
219:'las seis medias, desde Motor/real45.csv. El 16.229 de DEEP fijo no se ha recalculado.',227:'medias de los tres órdenes sobre 13.465 registros, desde gas.csv.'}
for i,t in nota.items():
    assert C[str(i)]['coincide'];pon(i,'estado','reproducido');pon(i,'como_se_comprobo',fu+t+' Antes: '+F[i]['como_se_comprobo'])
assert C['218']['coincide'];pon(218,'como_se_comprobo',fu+'9.994, 9.975 y 12.890, sumando Public/or.csv (325 bloques). El 10.743 de Google sigue sin recalcular, por eso se deja en coherente. Antes: '+F[218]['como_se_comprobo'])
assert C['261']['coincide'] and C['262']['coincide']
regla='LII sí deja la regla en datos/frente.py: primera compra de una parte de los encargos y después bloques de tamaño fijo, siempre por número de imágenes sin decidir. Escrita de nuevo y ejecutada con los votos originales: 100 de 100 ejecuciones iguales a su front.csv. '
pon(261,'estado','reproducido');pon(261,'como_se_comprobo',regla+'Con 75 % inicial y bloques de 128: 157 de media, 145 el peor de cinco órdenes, 5 rondas.')
pon(262,'estado','reproducido');pon(262,'como_se_comprobo',regla+'203 (2.368 encargos, 304,50 USD) sale en 1 de las 100: 75 % inicial, bloques de 64, semilla 56, 8 rondas. Es el mejor de sus cinco órdenes; los otros dan 184 a 192 y la media es 191,8. Que LV tomara de ahí la cifra es una deducción. Queda corregida la frase «no se ha alcanzado 203 con ninguna regla probada».')
pon(262,'limites','203 es un caso escogido, no una media. El ahorro depende sobre todo de cuántas rondas se acepten: 157 con 5, 202 con 12 y 234 con 22 de media. No conserva la distribución de opiniones y no se alteró ningún pago.')
q=C['332_cifras'];p=lambda k:f"{q[k][0]:.2f}".replace('.',',')
pon(332,'estado','reproducido');pon(332,'hallazgo','En una red pequeña de dígitos, el redondeo conjunto supera al más próximo a 2 bits, pero no a conservar la suma; desde 3 bits casi no hay diferencia.')
pon(332,'resultado',f"Acierto medio de cinco entrenamientos: a 2 bits, conjunto {p('2 bits joint')} %, suma {p('2 bits sum')} % y próximo {p('2 bits near')} %; a 4 bits, {p('4 bits joint')}, {p('4 bits sum')} y {p('4 bits near')} %")
pon(332,'como_se_comprobo',fu+'medias de transfer.csv (60 filas). joint.py, transfer.py y sus tablas están en Interacciones_LIX.zip. No se han repetido los entrenamientos.')
pon(332,'comparador','Redondeo al más próximo y redondeo que conserva la suma.');pon(332,'limites','Cinco inicializaciones, mismos 397 dígitos de prueba. Cinco entrenamientos no son cinco bancos de datos.')
pon(332,'respaldo','retrospectivo')
pon(514,'estado','reproducido');pon(514,'como_se_comprobo',F[514]['como_se_comprobo'].replace('Hay código en los ZIP recibidos, pero aquí no se ha ejecutado. ','')+' Ejecutado el 23-12-2026 (auditoría 16): checker.py da 1.296 parejas, 500 mutaciones y 393 testigos.')
cam='Descargas/CAMBRA_CODIGO_E_INFORMES_PARA_CLAUDE_2026-12-23.zip (recuperado)'
for i in [*nota,218,261,262,332]:F[i]['archivos']=F[i]['archivos']+[cam]
# 2. filas que decían de más
pon(130,'hallazgo','En la prueba guardada, certificar que se halló al menos el 99 % se logró en el control del 43 % del censo; con ese mismo riesgo habría bastado cerca del 35 %. Certificar cero pendientes exige casi todo.')
pon(130,'limites','El 43 % depende de dónde se pusieron los 18 controles: 194.638 consultas se quedan en el 98,96 % y 201.163 (34,6 %) ya llegan al 99 %, con la misma fórmula y el mismo recuento. '+F[130]['limites'])
pon(394,'hallazgo','Descartar por dominancia reduce las expansiones casi a la mitad en dos de las tres familias (solo un 7 % en la tercera), pero tarda más que una caché directa en las tres.')
# 3. cruce del JSON: decía lo contrario que el texto sobre LV
for a in X['arrastradas']:
    if a['cifra'].startswith('203 '):a.update(origen='LV, según el historial recuperado. LII da 157.',problema='No son dos cálculos distintos: 157 es la media de una configuración (bloques de 128, 5 rondas) y 203 el mejor de cinco órdenes de otra (bloques de 64, 8 rondas), con la misma regla.',accion='Citar medias junto a las rondas: 157 con 5, 192 con 9 y 202 con 12. No citar 203 como resultado típico. Comprar un 70 % menos desde el principio conserva el 99,68 % de los ganadores.')
    if a['cifra'].startswith('97,44'):a.update(cifra='97,44 frente a 151,91 consultas y cota del 0,0903 %',origen='LV, según el historial recuperado',problema='Hay informe, pero no código ni resultados por mapa. Además, una división sencilla con el mismo certificado da 97,14.',accion='No usarlas como resultado. Si se citan como antecedente, incluir siempre el 97,14. Las cifras recalculadas son las de LVI: 115,91 frente a 124,07.')
    if '29' in a['cifra'] and 'voto' in a['cifra']:a.update(cifra='29–34 % menos de votos',origen='LV: RTE −29,35 % y TEMP −34,24 %',problema='Aritmética correcta, sin código ni datos. No consta si se conservan todos los ganadores.',accion='No usarla hasta repetirla con los votos originales.')
for a in X['comprobaciones']:
    if a['afirmacion'].startswith('203 '):a.update(veredicto='encontrada: LV la da y sale al ejecutar la regla de LII, en 1 de 100 ejecuciones',estado='reproducido',detalle='Véase la fila LV de CIFAR-10H y auditoria/16/recalculo.json.')
    if a['afirmacion'].startswith('Reducción del 29'):a.update(veredicto='está en el historial de LV, sin código ni datos',estado='documentado',detalle='RTE 5.652 de 8.000 y TEMP 3.038 de 4.620.')
    if a['afirmacion'].startswith('97,44'):a.update(veredicto='las dos están en el historial de LV, sin código ni resultados por mapa',estado='documentado',detalle='El mismo historial da 97,14 para una división sencilla con el mismo certificado.')
for e in X['experimentos']:
    if e['division']=='humana' or 'CIFAR' in e['titulo']:e['hecho']='Hecho el 22-12-2026: la regla de certeza se abandona. Parar imagen a imagen con 3 votos de ventaja supera al número fijo. Datos en votos_cifar10h/.'
# 4. cobertura
V=C['archivos_por_version'];S='CAMBRA_CODIGO_E_INFORMES_PARA_CLAUDE_2026-12-23.zip'
filas_v=collections.Counter(f['version'] for f in F);nv=0
for c in X['cobertura']:
    v=c['version'];viejo=(c['material'],c['rastro'])
    if v in('XXIII','XXIV'):c.update(material='paquete',rastro=f'Recuperada el 23-12-2026: carpeta {v}/ dentro de Interacciones_XXV.zip. Sin filas en esta matriz.',prioridad='Leer sus resultados y añadir filas.')
    elif c['material']!='paquete' and v in V and V[v][0]:
        a,b=V[v];r='' if c['material']=='ninguno' else ' '+c['rastro']
        c.update(material='paquete',rastro=f'Recuperada el 23-12-2026: {a} de {b} archivos distintos disponibles, con código.'+('' if filas_v[v] else ' Sin filas en esta matriz.')+r,prioridad='Recalcular sus filas desde los archivos.' if filas_v[v] else 'Leer sus resultados y añadir filas.')
    if (c['material'],c['rastro'])!=viejo:
        nv+=1;c['archivos']=[f'Descargas/{S}']+c['archivos'];k=[n for n,l in enumerate(T) if l.startswith(f'| {v} | {viejo[0]} | ')];assert len(k)==1,v
        T[k[0]]=f"| {v} | {c['material']} | {esc(c['rastro'])} | {esc(c['prioridad'])} |"
# 5. texto
for f,s in zip(F,sitio):T[s[0]]=linea(f)
t='\n'.join(T);I=F[:338];cz=F[338:]
for e,n in collections.Counter(f['estado'] for f in I).items():t=re.sub(rf'(\| {e} \| [^|]+ \| )\d+( \|)',rf'\g<1>{n}\2',t,count=1)
N=dict(ia='1. IA',imagen='2. Imagen y fotónica',inspeccion='3. Inspección industrial',sensores='4. Sensores y telemetría',humana='5. Información humana',conciliacion='6. Conciliación remota',fundamentos='Fundamentos comunes')
def res(z):return ' | '.join(str(sum(f[a]==b for f in z)) for a,b in(('estado','reproducido'),('signo','favorable'),('signo','desfavorable'),('signo','neutral')))
i0=t.index('## Cognition Zero (H1');u,w=t[:i0],t[i0:]
def tabla(s,z):
    for d,nom in N.items():
        y=[f for f in z if f['division']==d]
        if y:s,h=re.subn(rf'\| {re.escape(nom)} \| \d+ \| \d+ \|.*',f'| {nom} | {len(y)} | {res(y)} |',s,count=1);assert h==1,nom
    return s
u=tabla(u,I);w=tabla(w,cz);w=re.sub(r'\| \*\*Total\*\* \|.*','| **Total** | **%d** | '%len(cz)+' | '.join(f'**{x}**' for x in res(cz).split(' | '))+' |',w,count=1)
nd=sum(f['estado']!='reproducido' for f in cz);w,h=re.subn(r'Las 118 restantes',f'Las {nd} restantes',w);assert h==1
u,h=re.subn(r'solo 6 filas proceden de una medición física o de tiempo','las 6 filas clasificadas como «instrumento» son tiempos de ordenador, no medidas de un aparato físico. Otras filas también llevan tiempos sin esa etiqueta',u);assert h==1
u,h=re.subn(r'\*\*Actualizada el 23 de diciembre de 2026:\*\*',f'**Copia corregida por la auditoría 16 el 23 de diciembre de 2026.** Cambios en `CAMBIOS.csv`. {nv} versiones que figuraban sin archivos ya los tienen.\n\n**Actualizada el 23 de diciembre de 2026:**',u);assert h==1
u=u.replace(' y no han cambiado.','.');t=u+w
a=next(a for a in X['arrastradas'] if a['cifra'].startswith('203 '));t,h=re.subn(r'\| 203 encargos evitados de 2\.571.*',lambda m:f"| {a['cifra']} | {a['origen']} | {a['problema']} | {a['accion']} |",t);assert h==1
t,h=re.subn(r'La cifra de partida es 157, no 203\.','La cifra de partida es 157 de media con 5 rondas; 203 es el mejor de cinco órdenes con 8 rondas.',t);assert h==1
for e in X['experimentos']:
    if 'CIFAR' in e['titulo']:e['advertencias']=e['advertencias'].replace('La cifra de partida es 157, no 203.','La cifra de partida es 157 de media con 5 rondas; 203 es el mejor de cinco órdenes con 8 rondas.')
open(A+'/MATRIZ_INTERACCIONES.md','w',encoding='utf-8').write(t);json.dump(D,open(A+'/MATRIZ_INTERACCIONES.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
cab=next(csv.reader(open(R+'/MATRIZ_INTERACCIONES.csv',encoding='utf-8-sig'),delimiter=';'));K='version division tipo hallazgo hipotesis comparador resultado archivos respaldo estado como_se_comprobo signo limites'.split()
with open(A+'/MATRIZ_INTERACCIONES.csv','w',encoding='utf-8-sig',newline='') as h:
    e=csv.writer(h,delimiter=';');e.writerow(cab);e.writerows([[N[f[k]] if k=='division' else ' | '.join(f[k]) if k=='archivos' else f[k] for k in K] for f in F])
with open(A+'/CAMBIOS.csv','w',encoding='utf-8-sig',newline='') as h:e=csv.writer(h,delimiter=';');e.writerow(['Fila (desde 0)','Versión','Campo','Antes','Después']);e.writerows(cambios)
print('filas tocadas',len({c[0] for c in cambios}),'versiones de cobertura actualizadas',nv,'estados',collections.Counter(f['estado'] for f in I),collections.Counter(f['estado'] for f in cz))
