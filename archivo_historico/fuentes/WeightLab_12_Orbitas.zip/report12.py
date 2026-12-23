"""Generate the private Spanish report from the archived arrays."""
import json,math,numpy as np, pathlib,os
from pathlib import Path
from statistics12 import CODES
def get(k):return json.load(open(k+'.json'))
def fmt(v,k=2,plus=False):
 return format(v,('+' if plus else '')+',.'+str(k)+'f').translate(str.maketrans(',.','.,')).replace('-','−')
def pct(x):return fmt(x,2,True)+' %'
def dot(x):return 'Sí' if x else 'No'
def write():
 a=get('results12');m=a['models'];pl=get('plans12');l=get('law12');e=l['fit'];h=l['direction_hold']
 bo=get('bound12');ct=get('contrast12');fac=get('factorial12');cv=get('cv12');extra=get('more12')
 ref=np.load('reference/sweep_main.npz')
 last=np.exp(ref['loss'][10].mean())
 head=get('bytes12')['common']
 bio={'F':'Gradientes al cuadrado','C':'Compensación entre capas','S':'Error de salida','P':'Ocho modos principales','G':'Asignación global'}
 def nick(i):return i+' · '+bio[i]
 def ar(i):return [m[i][k]['pct'] for k in ('main','extra')]
 j=min(CODES,key=lambda x:max(ar(x)));w=a['winner_pooled']
 both=[c for c in CODES if m[c]['both']];strict=[c for c in CODES if m[c]['supported']]
 people=lambda arr: ', '.join(arr) if arr else 'ninguna'
 n=pl['units']
 tab=['# WeightLab 12 · Órbitas','','**Prueba privada del 21 de diciembre de 2026**  ','Qwen2.5‑7B‑Instruct · 7.615.616.512 parámetros · 28 bloques · 152.064 clases','']
 def p(s=''):tab.extend([s,''])
 p('## Resultado a 3,5 bits efectivos')
 p(f'**Variantes que cumplen puntualmente en ambos lotes** — {people(both)}. **Con respaldo estadístico simultáneo** — {people(strict)}.')
 p('**F fue la mejor en las dos muestras.** Frente a los controles más exigentes de los cuatro disponibles, incluido el punto de cuatro bits efectivos de Órbitas 11, obtuvo −0,16 % en A y +0,14 % en B. La mejora observada no permite afirmar que tenga la misma calidad en textos nuevos. En el análisis primario, los límites superiores simultáneos para F fueron +4,15 % y +3,47 % frente a los tres controles fijados originalmente.')
 p(f'Frente a GPTQ‑Int4, el mejor de los tres controles originales, el menor aumento en el peor de los dos lotes corresponde a **{nick(j)}** con {pct(ar(j)[0])} y {pct(ar(j)[1])}. Es una regla descriptiva para responder a un límite que debe cumplirse dos veces. La menor perplejidad al agrupar los 2.048 objetivos corresponde a {w} ({fmt(m[w]["pooled_ppl"],4)}, {pct(m[w]["pooled_pct"])} frente al control emparejado). La media conjunta no sustituye al criterio por lote.')
 p(f'**Frente a Órbitas 11.** El punto anterior a 3,5 bits dio {fmt(last,4)} en la muestra principal. El mejor de los cinco de esta edición en esa muestra es {a["winner_main"]} con {fmt(m[a["winner_main"]]["main"]["ppl"],4)} ({pct(100*(m[a["winner_main"]]["main"]["ppl"]/last-1))} respecto al anterior). Cambiaron la codificación y el reparto, por lo que la diferencia no aísla un mecanismo. No se repitió aquel punto de 3,5 en la segunda muestra.')
 tab+=['| Vía | Bytes | Bits/peso | PPL A | Δ A | PPL B | Δ B | Cumple ambas |','|---|---:|---:|---:|---:|---:|---:|:---:|']
 for i,z in m.items():
  tab.append(f'| {nick(i)} | {fmt(z["bytes"],0)} | {fmt(z["bpw"],7)} | {fmt(z["main"]["ppl"],4)} | {pct(z["main"]["pct"])} | {fmt(z["extra"]["ppl"],4)} | {pct(z["extra"]["pct"])} | {dot(z["both"])} |')
 p()
 p('Un valor positivo indica peor perplejidad. A y B son 8 ventanas de 128 predicciones cada una en WikiText‑2 raw en inglés. Son los mismos textos que en pruebas previas. En las cinco variantes se puntuó cada posición con todas las clases. El primer bloque es el 0 y el último es el 27.')
 p('### Qué significa «4 bits» aquí')
 tab+=['| Referencia archivada | Bits/peso | PPL A | PPL B |','|---|---:|---:|---:|']
 for k,r in zip(('GPTQ','AWQ','GPTQ-E8'),(get('reference/gptq/summary')['bpw'],get('reference/awq/summary')['bpw'],3.96149)):
  tab.append(f'| {k} | {fmt(r,5)} | {fmt(a["controls"]["main"][k]["ppl"],4)} | {fmt(a["controls"]["extra"][k]["ppl"],4)} |')
 tab+=['| BF16 original | 16 | '+fmt(np.exp(np.load('reference/bf16.npz')['loss'].mean()),4)+' | sin registro |','']
 p('Los controles oficiales GPTQ‑Int4 y AWQ tienen proyecciones nominales de cuatro bits y vocabulario FP16. Su tasa es la del archivo safetensors con cabeceras, excluidos los JSON externos. GPTQ‑E8 utiliza las tablas de Órbitas 10. Los controles se recuperaron de los registros de Órbitas 11 y se cotejaron las entradas y etiquetas. GPTQ‑Int4 fue el mejor de los tres en ambos lotes. La comparación solo cubre estas implementaciones. No establece cuál es la mejor técnica disponible en general.')
 p('Para cada lote se calcula la NLL media de predicción del token siguiente. Su exponencial es la perplejidad. La condición exacta es $L-L_{ref}<\\ln(1,02)$, aproximadamente 0,01980263 nats. Los dos umbrales de PPL son '+ ' y '.join(fmt(1.02*a['controls'][s]['GPTQ']['ppl'],6) for s in ('main','extra'))+'. El 2 % se aplica a la razón de perplejidades. Ningún resultado afirma equivalencia en razonamiento o comprensión general.')
 tab+=['| Vía | Acierto A | Acierto B | Superior A | Superior B | Δ vs GPTQ‑E8 A | Δ vs GPTQ‑E8 B |','|---|---:|---:|---:|---:|---:|---:|']
 for i,z in m.items():
  vals=[fmt(z[s]['top1']*100)+' %' for s in ('main','extra')]+[pct(z[s]['upper']) for s in ('main','extra')]+[pct(z[s]['by_control']['GPTQ-E8']) for s in ('main','extra')]
  tab.append('| '+i+' | '+' | '.join(vals)+' |')
 p()
 p('Las columnas «Superior» son límites superiores unilaterales aproximados del aumento de PPL frente al control más exigente. Se remuestrean ventanas emparejadas dentro de cada lote 100.000 veces, con semilla 20261221. Se toma el percentil 95 del máximo de las desviaciones de NLL centradas y divididas por sus errores estándar observados para 5 × 2 × 3 contrastes. Se incorpora el peor control para cada variante y lote. Solo hay ocho ventanas por lote. El método no corrige la reutilización histórica de textos, posibles dependencias entre fragmentos ni el diseño anterior. Los contrastes secundarios se muestran por separado.')
 p('### Sensibilidad al incluir el modelo de cuatro bits de Órbitas 11')
 eff=get('effective12');q=eff['info']
 p(f'El control interno de {fmt(eff["bpw"],6)} bits reales consiguió PPL {fmt(q["main"]["wl11"],4)} y {fmt(q["extra"]["wl11"],4)}. Si se añade a los tres controles iniciales, la mejor referencia cambia a {q["main"]["winner"]} en A y es {q["extra"]["winner"]} en B. La comparación limitada a los dos modelos de hasta cuatro bits efectivos selecciona {q["main"]["best_under_cap"]} en A y {q["extra"]["best_under_cap"]} en B. Este control procede de una rejilla elegida en textos ya vistos.')
 tab+=['| Vía | Mejor de cuatro A | Mejor de cuatro B | Mejor ≤4 bits A | Mejor ≤4 bits B |','|---|---:|---:|---:|---:|']
 for i,z in eff['models'].items():
  tab.append('| '+i+' | '+' | '.join(pct(z[t][mode]) for mode in ('all','effective') for t in ('main','extra'))+' |')
 p()
 p('Los límites superiores secundarios para 40 contrastes y la sensibilidad a quitar una ventana están en effective12.json. Este contraste se fijó antes de leer las pérdidas de los cinco modelos y se presenta por separado del protocolo inicial.')
 p('## Qué demuestra el 2 % sobre estas ventanas')
 radii=get('certify12')['models']
 p('Con las pérdidas almacenadas se pueden demostrar los 40 contrastes individuales sin depender del redondeo de la tabla. Para cada lote y control se resta su NLL de la del candidato. La degradación relativa es estrictamente inferior al 2 % si la diferencia media es menor que $\\ln(1,02)$. Se convirtieron los valores binarios archivados en fracciones y se acotó el logaritmo por sumas alternadas. Las cinco variantes satisfacen la desigualdad en ambos lotes frente a los cuatro controles. Toda mezcla de los dos lotes con las mismas ponderaciones para los modelos conserva la desigualdad por convexidad de la combinación de NLL.')
 p('Para comprobar si el resultado depende de una ventana, se calcula cuánta masa del promedio uniforme es posible redistribuir a las ventanas más desfavorables antes de tocar el límite. Se trata de variación total entre distribuciones de peso sobre los mismos ocho textos de cada lote. El anexo certificado12.md contiene la prueba y la verificación por programación lineal.')
 tab+=['| Vía | Redistribución segura en A | En B |','|---|---:|---:|']
 for i,z in radii.items():tab.append('| '+i+' | '+' | '.join('< '+fmt(z[t]['guaranteed_pct'],4)+' %' for t in ('main','extra'))+' |')
 p()
 p('Para F, eliminar cualquier ventana y repartir su peso entre las otras siete desplaza el 12,5 %. Permanece por debajo del umbral en los dos lotes frente a las cuatro referencias. Esta propiedad no se extiende a eliminar palabras selectivamente ni a añadir documentos. Las bandas estadísticas responden a una pregunta diferente.')
 rf=get('replayF12')
 p(f'La exportación de F consta de {rf["files"]} archivos y {fmt(rf["bytes"],0)} bytes. Se comprobaron los tamaños y huellas, y se repitieron desde disco las primeras 128 predicciones de cada lote. Coincidieron {rf["same_top1"]} de {rf["n"]} resultados top 1. La diferencia máxima de NLL fue {rf["max_nll_error"]:.3g} nats con una segunda normalización de probabilidades.')
 p('## La ley que se puso a prueba')
 p(f'Si el daño local es $a_i 2^{{-2r}}$, aumentar la tasa en $h$ multiplica la energía del error por $2^{{-2h}}$. La igualdad se deduce al dividir las dos expresiones. **El supuesto sobre el daño hay que medirlo**. El experimento incluye {fmt(n,0)} franjas de entrada de 512 canales. Se usaron {fmt(e["n"],0)} con medidas positivas y una diferencia superior a 0,05 bits. En cada una se decodificaron las dos alternativas y se compararon sus salidas sobre 64 posiciones reservadas. Los casos excluidos siguen contando para los bytes y la evaluación completa.')
 p(f'En {fmt(e["better"],0)} franjas descendió el error. La mediana del salto fue {fmt(e["rate_change"]["median"],4)} bits. La proporción de energía restante fue del {fmt(100*e["measured"]["median"])} % observado y {fmt(100*e["predicted"]["median"])} % predicho. El error relativo absoluto mediano fue {fmt(e["relative_error_pct"]["median"])} %. El exponente estimado por mínimos cuadrados sin intercepto fue {fmt(ct["exponent_ls"],4)} y al omitir un bloque varió de {fmt(ct["loo_min"],4)} a {fmt(ct["loo_max"],4)}.')
 tab+=['| Predicción del cociente de energías | Error relativo absoluto mediano |','|---|---:|']
 for q,k in [('Ley fijada, exponente 2','fixed_exponent'),('Constante de 1/4','flat_quarter'),('Mediana de los otros bloques','empirical_constant_loo'),('Exponente de los otros bloques','fitted_exponent_loo')]:
  tab.append('| '+q+' | '+fmt(ct[k]['medape'],3)+' % |')
 p()
 p(f'El {fmt(ct["pct_between_090_098"])} % de saltos está entre 0,90 y 0,98 bits. Una constante estimada con los demás bloques es por tanto una prueba importante. Dos medidas por franja no identifican una curva completa ni permiten extrapolar hasta un bit. El equilibrio de beneficios marginales se demuestra para una relajación convexa y separable. No se deduce la misma regla para flujos indivisibles o pérdidas no separables.')
 p('### Prueba adicional con saltos de precisión mayores')
 wide=get('wide12')
 p(f'Tras observar la poca variación del salto, se comprimieron otras ocho veces las mismas 45 franjas seleccionadas de Q, K y V en cinco bloques. Las consignas van de 1,75 a 5,25 bits en incrementos de 0,5. Los {wide["n"]} contrastes comparan las otras siete tasas con la primera. El salto real va de {fmt(wide["dR"][0])} a {fmt(wide["dR"][1])} bits. La pendiente ajustada con origen fijo fue {fmt(wide["exponent"],4)}. Disminuyó la energía en {wide["step_decreases"]} de 315 pasos consecutivos.')
 tab+=['| Tasa objetivo final | Salto real mediano | Queda según fórmula | Queda observado | Error mediano de fórmula | Error mediano de mediana por salto |','|---:|---:|---:|---:|---:|---:|']
 for b in wide['bands']:
  tab.append('| '+fmt(b['nominal'])+' | '+fmt(b['dR'],3)+' | '+' | '.join(fmt(v,3)+' %' for v in (100*b['predicted'],100*b['observed'],b['medape'],b['baseline']))+' |')
 p()
 p(f'El error mediano de la fórmula en esta prueba fue {fmt(wide["law"]["median"])} %, frente a {fmt(wide["constant"]["median"])} % con una constante global de las otras cuatro profundidades y {fmt(wide["by_step"]["median"])} % con una mediana distinta en cada salto aprendida en esas profundidades. Se reutilizaron los contextos auxiliares. Son 45 franjas de atención medidas repetidamente, no 315 experimentos independientes ni ocho modelos completos. Véanse wide12.md y wide12.csv.')
 p('### Qué aporta corregir la curva a tasas bajas')
 tr=get('transferlaw')
 p(f'Se ensayó la hipótesis $D_i(r)=a_i/(2^{{2r}}-\\kappa)$, que supone un término de realimentación proporcional al propio error. Se fijó un único coeficiente de {fmt(tr["kappa"],4)} con los 315 cocientes de Q, K y V. Se mantuvo fijo al pasar a 36 franjas de O y del MLP en los bloques 21, 24 y 27 y a las otras 64 posiciones de los mismos contextos. Es una comprobación interna posterior al primer resultado. No hay independencia por documento.')
 tab+=['| Predictor entrenado o fijado en QKV | Error mediano desde 1,75 | Error mediano entre tasas vecinas |','|---|---:|---:|']
 for key,name in [('classic','Exponente fijo 2'),('free_exponent','Exponente estimado en QKV'),('finite','Curva corregida con un coeficiente'),('empirical','Siete medianas de QKV')]:
  tab.append('| '+name+' | '+' | '.join(fmt(tr[t]['models'][key]['medape'])+' %' for t in ('anchored','adjacent'))+' |')
 p()
 p('La tabla mide la precisión al predecir la energía relativa de errores locales. El ajuste no se usó para seleccionar los cinco modelos. Su fórmula se puede reescribir con un desplazamiento de tasa en una familia matemática ya conocida. La derivación, el protocolo y el contraste con [Kipnis y Reeves](https://arxiv.org/pdf/2001.03243#page=18) se detallan en transferlaw.md e IP12.md.')
 p('La corrección redujo el error mediano del 32,98 % al 3,05 % cuando se parte de 1,75 bits. La tabla de siete medianas obtuvo el 1,62 %. La forma corregida resume bastante bien el comportamiento con un solo coeficiente, pero no es el predictor más preciso de los ensayados. Los datos no respaldan una ley exacta y universal de exponente dos.')
 p('### ¿Se conserva la dirección del error?')
 p('Sea $G$ el error agregado en el espacio de respuestas, $a$ el de una franja y $b$ el nuevo. La mejora de norma al cuadrado es exactamente $2\\langle G,a-b\\rangle-\\|a-b\\|^2$. Si $b=2^{-h}a$ y $a$ es no nulo, la mejora es positiva si y solo si $\\langle G,a\\rangle/\\|a\\|^2>(1-2^{-h})/2$. Para un bit, el umbral es 1/4. Esa regla de signo depende de que se conserve la dirección.')
 p(f'En las coordenadas apartadas del ajuste cruzado, el coseno mediano fue {fmt(h["cosine"]["median"],4)}. Solo {fmt(h["above_095"],0)} de {fmt(h["n"],0)} superaron 0,95. La regla direccional acertó el signo en {fmt(100*h["signs_correct"]/h["n"])} % de los casos. Suponer siempre una mejora habría acertado en {fmt(100*h["always_improve"]/h["n"])} %. La cota del residuo certificó {fmt(h["sign_certificates"],0)} signos. Se trata de proyecciones de gradientes, sin medir directamente el desplazamiento Fisher de los logits. La retropropagación se comparte, de modo que estas coordenadas no son datos independientes.')
 p(f'C cambió {bo["differences"]["G"]["C"]} decisiones de G. La energía cruzada de C cambió {pct(l["cross_train_C_vs_G_pct"])} en el ajuste y {pct(l["cross_hold_C_vs_G_pct"])} en las otras coordenadas. El cambio real de perplejidad de C sobre G fue '+ ' y '.join(pct(100*(m['C'][s]['ppl']/m['G'][s]['ppl']-1)) for s in ('main','extra'))+' en A y B. El término conjunto incluye las contribuciones individuales y las cruzadas.')
 p('La estimación de la dirección no se sostuvo. La reducción de la energía conjunta en calibración no se trasladó a las coordenadas apartadas. C sí superó a G en las dos muestras de texto. Esto respalda investigar cómo se eligieron las franjas, pero no basta para atribuir la mejora a una cancelación estable entre capas.')
 p('### Qué asignación predijo cada objetivo')
 tab+=['| Objetivo de calibración | Reparto preferido | ρ con NLL en A | ρ en B |','|---|---|---:|---:|']
 for i,q in a['ranking'].items():tab.append('| '+i+' | '+q['pick']+' | '+fmt(q['main'],2)+' | '+fmt(q['extra'],2)+' |')
 p()
 p(f'La correlación de Spearman compara únicamente cinco configuraciones. G queda como máximo a {fmt(pl["models"]["G"]["certificate_separable"]["max_gap_pct"],6)} % del óptimo de su función discreta. La cota correspondiente al objetivo conjunto C es {fmt(bo["max_gap_pct"],6)} %. Ninguno de estos certificados garantiza una determinada perplejidad. Las demostraciones, el contraejemplo y la identificación de los supuestos están en Ley12.md y addendum12.md.')
 p('## Contrastes secundarios')
 p(f'### Interacción de los bloques 23 y 27')
 p('El contraste original entre 23 y 25 fue inviable. G no eligió ningún ascenso para el 25. Antes de medir la PPL se eligió como sustituto el bloque posterior al 23 con más bytes de ascensos, el 27. El protocolo y su enmienda están en supplement12.md y amendment12.md.')
 p(f'Se retiraron los ascensos de G del bloque 23 ({fmt(fac["size"]["A"]/1e6)} MB) y del 27 ({fmt(fac["size"]["B"]/1e6)} MB), por separado y juntos. Los otros 26 bloques se mantienen. El modelo 11 de esta tabla vuelve a ejecutar los últimos cinco bloques desde el estado de G. La diferencia máxima de NLL por token frente a G fue {fac["replay_abs_max"]:.3g} nats y coincidieron {fmt(fac["replay_same_tokens"],0)} predicciones de 2.048.')
 tab+=['| Precisión retenida | Bits/peso | PPL A | PPL B |','|---|---:|---:|---:|']
 for i,k in [('00','Ninguno de los dos'),('10','Solo 23'),('01','Solo 27'),('11','Ambos, G')]:
  tab.append('| '+k+' | '+fmt(8*fac['bytes'][i]/7615616512,6)+' | '+' | '.join(fmt(extra['scores'][s][i]['PPL'],4) for s in ('main','extra'))+' |')
 p()
 p('La interacción $I=L_{11}-L_{10}-L_{01}+L_{00}$ es el cambio en el beneficio de proteger el bloque 23 según esté protegido el 27. Si las contribuciones de NLL fueran exactamente aditivas sería cero. Se informa la media y el error estándar descriptivo entre las ocho ventanas. No se atribuye significación a un único par de bloques.')
 p('G daba más beneficio por MB al bloque '+('23' if extra['pred_order_A_first'] else '27')+'.')
 for s,k in zip(('main','extra'),('A','B')):
  q=extra['factorial'][s];r=q['interaction']
  p(f'**Lote {k}.** Interacción de {fmt(r["mean"],6,True)} nats, error estándar {fmt(r["se"],6)}. Con el otro bloque a menor precisión, aportaron {fmt(q["A_if_no_B"]["mean"],7,True)} y {fmt(q["B_if_no_A"]["mean"],7,True)} nats por MB, respectivamente. Con el otro protegido aportaron {fmt(q["A_if_B"]["mean"],7,True)} y {fmt(q["B_if_A"]["mean"],7,True)}. Un beneficio negativo indica que ampliar la precisión empeoró esa media.')
 p('La predicción del orden falló en ambos lotes. La precisión adicional en el bloque 27 redujo la pérdida media y la del 23 la elevó en estas configuraciones. La interacción cambió de signo entre lotes. Este par no demuestra que los errores se cancelen de manera estable.')
 p('### Corrección de activaciones')
 p(f'Se reservaron {fmt(cv["extra"],0)} bytes mediante la retirada de {len(cv["removed"])} ascensos. Se estimaron desplazamientos normalizados por bloque, distinguiendo el primer token del resto y ajustando la intensidad con las seis ventanas de calibración. La ablación conserva el mismo reparto de matrices con la corrección apagada. La prueba es secundaria y carece de ajuste de multiplicidad con las cinco vías primarias.')
 tab+=['| Método | Bytes | PPL A | Δ A | PPL B | Δ B |','|---|---:|---:|---:|---:|---:|']
 for i,k,b in [('unadjusted','Ablación','unadjusted'),('CV','Corrección','total')]:
  tab.append('| '+k+' | '+fmt(cv[b],0)+' | '+' | '.join(fmt(extra['scores'][s][i]['PPL'],4)+' | '+pct(extra['scores'][s][i]['delta_pct']) for s in ('main','extra'))+' |')
 p()
 p('La corrección cambió la PPL respecto a las mismas matrices sin ella en '+ ' y '.join(pct(extra['CV'][s]['vs_base_pct']) for s in ('main','extra'))+' en A y B, respectivamente.')
 joint=get('joint12')['models'];rp=get('replay12')
 p('### Control conjunto de las siete configuraciones')
 p('Como comprobación adicional después de ver la ablación, se amplía el remuestreo a 56 contrastes. Se incluye el extremo de cuatro bits efectivos de Órbitas 11. El control de menor NLL global por lote es el más exigente. Los límites superiores conservan las limitaciones de las ocho ventanas y del uso repetido de los mismos textos.')
 tab+=['| Vía | Δ A | Δ B | Superior A | Superior B |','|---|---:|---:|---:|---:|']
 for tag,it in joint.items():
  tab.append('| '+dict(CV='Corrección',unadjusted='Ablación').get(tag,tag)+' | '+' | '.join(pct(it[t][mode]) for mode in ('vs_best','upper') for t in ('main','extra'))+' |')
 p()
 p(f'La ablación sin corrector se escribió en {rp["files"]} archivos con {fmt(rp["bytes"],0)} bytes, equivalentes a {fmt(rp["bpw"],7)} bits por parámetro. Se leyó desde el directorio exportado con un lector separado y una segunda normalización de probabilidades. En la primera ventana de cada lote coincidieron {rp["same_top1"]} de {rp["n"]} predicciones. La mayor discrepancia por token fue {rp["max_nll_error"]:.3g} nats. Es una verificación de coherencia en dos ventanas de la prueba, no una evaluación con nuevos documentos.')
 p('Durante la prueba principal el sistema terminó el proceso tras el bloque 16. Se reanudó desde la instantánea de ese bloque comprobando la huella de la misma asignación. Los bloques siguientes, el vocabulario y las métricas se completaron sin cambiar el protocolo.')
 p('El corrector de activaciones no mejoró a su ablación en ninguno de los lotes. La vía F resultó más precisa en los dos. La elegiría para replicar la prueba en documentos nuevos, conservando el modelo y el umbral fijados antes de mirar los resultados.')
 p('## Integridad y alcance')
 p('Los pesos de F se entregan aparte, distribuidos en siete archivos ZIP. Descomprimir las siete partes en la misma carpeta para reunir model12. Las huellas de los siete ZIP están en parts12.tsv. La primera parte incluye el lector de CPU, la licencia, instrucciones y las 267 huellas individuales. El directorio del modelo es el objeto al que se aplica la tasa. El contenedor de transporte y el software del lector están fuera del cómputo.')
 p(f'Los 264 intervalos de los cuatro archivos BF16 cubren los 339 tensores. Se volvieron a cuantizar las 196 proyecciones y las dos tablas de vocabulario. Se conservaron sesgos y normalizaciones. Cada candidato contiene {fmt(sum(x[0] for x in head.values()),0)} bytes comunes más 196 cargas, cada una con su permutación, longitudes, escalas y códigos. Se serializaron en memoria y se cotejaron sus longitudes y SHA‑256. El máximo es $\\lfloor3,5\\times7.615.616.512/8\\rfloor=3.331.832.224$ bytes. El paquete contiene las pruebas y permite regenerar los modelos. No almacena los cinco archivos de pesos completos.')
 p('Se usaron seis ventanas de calibración con 768 posiciones y cuatro auxiliares de 32, excluidas de la selección de flujos. El gradiente firmado se calculó en las primeras 256 posiciones. El estudio secundario usa una parte de esas mismas señales. Las operaciones de inferencia se hicieron en CPU con FP32 y pesos recuperados por matriz. No se midieron latencia de servicio, consumo eléctrico, VRAM, otras familias de modelos o evaluaciones de capacidades.')
 p('## Novedad y decisión')
 p('El dato más útil para una réplica es el cambio de la vía F frente a Órbitas 11 en la misma muestra. Usar gradientes al cuadrado y redistribuir precisión tiene antecedentes. La hipótesis de que la cancelación estable entre capas explique la mejora no ha quedado demostrada.')
 p('Mantendría el trabajo confidencial y aplazaría una solicitud amplia. La regla de [beneficio marginal por parámetro](https://arxiv.org/html/2611.35589v1) y la [compensación entre capas](https://arxiv.org/abs/2607.14630) ya tienen antecedentes. La solicitud europea [EP4677486A1](https://patents.google.com/patent/EP4677486A1/en) trata la selección de precisión por sensibilidad. No se ha establecido la novedad de una implementación más estrecha, ni se ha probado libertad de explotación. El anexo IP12.md documenta fuentes, límites de acceso y criterios de la OEP y el INPI. No se ha presentado ni publicado nada.')
 p('Antes de proponer un artículo experimental sobre la discrepancia entre error local y calidad global, convendría fijar un reparto y repetirlo en documentos nuevos, ampliar el rango de saltos de precisión y ensayar otra familia. Para una decisión sobre protección industrial haría falta aislar el procedimiento de interés, reproducir un efecto técnico frente a competidores comparables y revisar las reivindicaciones con un especialista.')
 Path('WeightLab_12_Orbitas.md').write_text('\n'.join(tab))
if __name__=='__main__':write()
