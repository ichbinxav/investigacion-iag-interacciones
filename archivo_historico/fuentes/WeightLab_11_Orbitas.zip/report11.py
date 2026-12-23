from pathlib import Path
import numpy as np,math,json,sys
def load(name):return json.load(open(name+'.json'))
def f(n,d=2):return f'{float(n):.{d}f}'.replace('.',',').replace('-','−')
def p(n):return ('+' if n>0 else '')+f(n)+' %'
def phase(d):return str(d['name']).replace('.',',') if d else '—'
def names(q):return ', '.join(str(x).replace('.',',') for x in q)
def sentence(k):
 if not k:return 'Ninguno de los 16 candidatos pasa el criterio.'
 return 'Pasa desde el candidato de '+phase(k)+' bits en orden de bytes. Es un mínimo entre los medidos.'
def report():
 a=load('outcomes');h=load('confirmation');b=load('resampling');w=load('shared');re=load('replayed')
 C=a['candidates'];r=a['best_global'];s=h['best'];t=a['minima']['2'];y=a['pareto'];sec={q['name']:q for q in h['controls']}
 sig=[q['index'] for q in h['candidates'] if q['vs_all']['pct']<2 and C[q['index']]['vs_all']['pct']<2]
 assert re['changed']==0 and re['n']==128
 common=sum(z[0] for z in load('index')['common'].values())
 text=[]
 def row(*args):text.append('| '+' | '.join(map(str,args))+' |')
 def pr(s=''):text.append(s)
 def header(s):pr();pr('## '+s);pr()
 def table(*args):pr();row(*args);row('---',*(['---:']*(len(args)-1)))
 pr('# WeightLab 11 · Órbitas')
 pr()
 pr('20 de diciembre de 2026 · Informe privado · Barrido de almacenamiento y calidad')
 pr()
 pr('**Resultado del barrido.** En la primera muestra, el modelo de 4,0 bits obtuvo la menor perplejidad y fue el único del barrido original que cumplió el límite del 2 %. En el segundo lote, su variación fue de '+p(h['candidates'][-1]['vs_all']['pct'])+' frente a GPTQ. El resultado se mantuvo por encima del umbral al omitir por turnos cada uno de los ocho fragmentos del segundo lote. El equilibrio que da la misma prioridad a los bytes y a la calidad se situó en 3,3 bits. La sección 7 detalla las cinco variantes exploratorias adicionales, incluidas dos maneras de mejorar la primera medición a 3,9 sin aumentar el tamaño.')
 header('1. Tres decisiones diferentes')
 table('Criterio','Tope en bits','Bits efectivos','GB','PPL','Variación¹','Límite superior²')
 for label,z in [('Menor tamaño observado al 2 %',t['point']),('Menor tamaño con respaldo simultáneo',t['simultaneous']),('Menor perplejidad',y['lowest_nll']),('Equilibrio sin restricciones',y['compromise']),('Equilibrio que pasa el 2 % observado',t['compromise_point'])]:
  if z is None:row(label,*['—']*6);continue
  q=C[z['index']];row(label,phase(q),f(q['budget'],6),f(q['bytes']/1e9,3),f(q['ppl'],4),p(q['vs_all']['pct']),p(q['vs_all']['upper_pct']))
 pr()
 pr('¹ Variación de perplejidad respecto de '+r['name']+', el control de 4 bits con menor pérdida media de la primera muestra. Se exige un resultado estrictamente inferior a '+f(r['ppl']*1.02,6)+'. Un signo positivo indica empeoramiento. GB decimales. El guion indica que ningún candidato satisfizo el criterio.')
 pr()
 pr('² Límite superior aproximado al 95 % con ajuste simultáneo de candidatos y controles mediante remuestreo por ventana. No es un certificado universal. La primera muestra tiene ocho ventanas y ya se utilizó en otros ensayos.')
 pr()
 pr('**Mínimo estadístico.** '+('No se pudo demostrar con este procedimiento que un candidato se mantenga por debajo del 2 % al generalizar.' if not t['simultaneous'] else 'El primer presupuesto con límite superior inferior al 2 % fue '+phase(t['simultaneous'])+' bits. El remuestreo es exploratorio.'))
 pr()
 pr('**Candidatos que pasan puntualmente en ambos lotes.** '+(', '.join(phase(C[i]) for i in sig)+' bits.' if sig else 'Ninguno de los que se repitieron.'))
 pr()
 pr('El compromiso minimiza la distancia al ideal de menor almacenamiento y menor pérdida logarítmica tras normalizar ambas variables por su rango observado. Con un peso del 25 %, 50 % o 75 % para el almacenamiento, el tope elegido es, respectivamente, '+', '.join(phase(y['sensitivity'][str(k)]) for k in (.25,.5,.75))+' bits. Estos pesos son preferencias explícitas. Las consecuencias se pueden explorar en la vista interactiva.')
 pr()
 pr('**Qué puede cambiar la conclusión.** La condición es PPL del modelo dividido por la menor PPL de las referencias, estrictamente por debajo de 1,02. Si otro método de cuatro bits obtuviera en exactamente estas posiciones una PPL de '+f(C[-1]['ppl']/1.02,6)+' o menor, el candidato de 4,0 dejaría de cumplir el criterio, salvo redondeo en la última cifra. Frente al propio BF16, el cambio de ese candidato fue '+p(100*(C[-1]['ppl']/a['bf16']['ppl']-1))+'.')
 pr()
 pr('El modelo de 3,3 reduce el tamaño un '+f(100*(1-C[8]['bytes']/C[-1]['bytes']))+' % frente al de 4,0. A cambio, su perplejidad aumenta un '+f(100*(C[8]['ppl']/C[-1]['ppl']-1))+' % respecto de ese modelo. Si el 2 % es obligatorio, el equilibrio sin restricciones queda descartado.')
 header('2. Qué se midió')
 pr('Se recodificaron las 196 proyecciones y las dos matrices del vocabulario directamente desde Qwen2.5‑7B‑Instruct BF16. Se contaron los 7.615.616.512 parámetros originales de los 339 tensores. La evaluación incluye 28 bloques, atención causal, proyecciones MLP, sesgos, normalizaciones, entrada, salida y las 152.064 clases. La lectura se realizó por capas en CPU con productos en FP32. La tasa incluye configuración, tokenizador, estructura de formato, matrices pequeñas, tablas, escalas, permutaciones e índices. Los elementos comunes ocupan '+str(common)+' bytes por modelo y están incluidos en cada fila. No se cuenta el software genérico de inferencia.')
 pr()
 pr('La calibración usó 768 entradas de WikiText‑2 raw en inglés. Cada prueba aporta 1.024 predicciones agrupadas en ocho contextos independientes en la ejecución, sin filtrar palabras por frecuencia. El segundo lote usa textos distintos del primero. Ninguno es una validación de terceros. Los tres archivos de índices y sus comprobaciones se documentan en ControlMuestras.md.')
 table('Referencia','Bits efectivos³','PPL principal','Aciertos de 1.024','PPL adicional','Aciertos de 1.024')
 row('Qwen BF16','16,0000',f(a['bf16']['ppl'],4),round(1024*a['bf16']['top1']),'—','—')
 for q,u in zip(a['controls'],[5575381144,5570829760,3771151081]):
  row(q['name'],f(u*8/7615616512,5),f(q['ppl'],4),round(1024*q['top1']),f(sec[q['name']]['ppl'],4),round(1024*h['top1'][q['name']]))
 pr()
 pr('³ BF16 se expresa por su tasa de pesos. Las dos referencias oficiales conservan entrada y salida FP16. Se contabilizan sus archivos safetensors con cabeceras, sin sumar los JSON externos. GPTQ‑E8 es un control de tasa efectiva que mantiene el núcleo GPTQ y las tablas de Órbitas 10. Se usa una sola referencia por lote, elegida por menor NLL global. No se ha demostrado que sea la mejor implementación de cuatro bits existente. El nuevo lector GPTQ reprodujo sin diferencias las pérdidas y las predicciones nominales archivadas del primer lote.')
 header('3. Las 16 medidas del modelo completo')
 table('Tope','Bits reales','Bytes','PPL','Frente a GPTQ','Frente a AWQ','Frente a GPTQ‑E8','Aciertos','Pareto')
 for q in C:
  row(phase(q),f(q['budget'],6),q['bytes'],f(q['ppl'],4),*[p(q['vs_controls'][k]['pct']) for k in ('GPTQ','AWQ','GPTQ-E8')],round(1024*q['top1']),'Sí' if q['index'] in [item['index'] for item in y['point']] else '—')
 pr()
 pr('No se impuso monotonía a la perplejidad. Se eligió una de dos codificaciones E8 por grupo de 512 canales con realimentación triangular del error. El incremento de precisión favorece primero los bloques iniciales y reserva el sobrante para la parte final. La columna Pareto incluye las soluciones que ninguna otra iguala o mejora en las dos métricas con al menos una mejora estricta. Una sola asignación por presupuesto no abarca todas las maneras posibles de repartir esos bits. El fichero grid.csv incluye las variaciones sin redondear.')
 pr()
 pr('**Cómo interpretar el ahorro.** El modelo de 4,0 ocupa '+f(C[-1]['bytes']/1e9,4)+' GB con sus archivos auxiliares, un '+f(100*(1-C[-1]['bytes']/5575381144))+' % menos que los pesos oficiales de GPTQ, que ya suman 5,575 GB sin añadir sus JSON. Respecto del control GPTQ‑E8 de 3,9615 bits, que también cuenta su información auxiliar, necesita '+f((C[-1]['bytes']-3771151081)/1e6,2)+' MB más. La mejora observada en ese caso se obtiene con algo más de espacio. Las cifras no son una medida de VRAM ni de latencia.')
 header('4. Comprobación en otro lote')
 pr('Se eligieron los casos antes de mirar sus resultados en el lote adicional. La regla figura en confirm.md. El segundo umbral es '+f(1.02*s['ppl'],6)+' respecto de '+s['name']+'. Los límites de la extensión se ajustan simultáneamente al subconjunto repetido y a sus tres controles.')
 table('Tope','PPL adicional','Variación','Límite superior 95 %','Aciertos','Pasa en ambos lotes')
 for q in h['candidates']:
  row(phase(q),f(q['ppl'],4),p(q['vs_all']['pct']),p(q['vs_all']['upper_pct']),round(q['top1']*1024),'Sí' if q['index'] in sig else '—')
 pr()
 pr('No se puede extraer un mínimo del segundo lote entre todas las tasas porque solo se repitió esta selección. Mantener el umbral en dos mediciones puntuales no garantiza no inferioridad en producción.')
 pr()
 po=load('pooled')
 pooled=po['candidates'][-1]
 pr('**Qué pasa al juntar los textos.** En un resumen posterior, las 2.048 posiciones de ambos lotes dan una PPL de '+f(pooled['ppl'],4)+' para 4,0 y de '+f(po['best_global']['ppl'],4)+' para '+po['best_global']['name']+'. La diferencia es '+p(pooled['vs_all']['pct'])+'. Se promedian pérdidas en nats antes de exponenciar. El límite superior unilateral aproximado al 95 % es '+p(pooled['vs_all']['upper_pct'])+' al considerar las tres tasas repetidas y los tres controles. El cálculo de pooled.json condiciona a esa selección. No corrige haber elegido los tres modelos con la muestra inicial. Agrupar los textos no resuelve el incumplimiento del segundo lote ni permite establecer un mínimo conjunto entre 16 configuraciones.')
 header('5. Sensibilidad al texto')
 table('Tolerancia','Menor tope observado','Menor tope con límite superior admisible')
 for k,v in a['minima'].items():row(k.replace('.',',')+' %',phase(v['point']),phase(v['simultaneous']))
 pr()
 pr('En el umbral cero se admite igualdad. Para los demás se exige mejora estricta sobre el límite. El procedimiento principal utiliza 20.000 réplicas pareadas por fragmentos con semilla 20261220. La auditoría adicional enumera todas las multiplicidades enteras de las ocho ventanas. Hay 6.435 vectores de recuentos no negativos cuya suma es ocho. Para cada vector de recuentos se suman los 8! divididos por los factoriales de los recuentos. La suma de esas multiplicidades es 8⁸ = 16.777.216. Cada modelo usa el mismo vector en cada comparación.')
 table('Selección en la primera muestra','Veces que se mantiene al remuestrear')
 for name,tag,z in [('Menor perplejidad','min_ppl',y['lowest_nll']),('Equilibrio','balance',y['compromise']),('Mínimo del 2 % o ausencia','min_rate',t['point'])]:
  row(name,f(100*b[tag][z['index'] if z else 16]/b['total'],2)+' %')
 pr()
 pr('La enumeración elimina el error Monte Carlo dentro del esquema de remuestreo, pero no amplía el conjunto de textos. La fracción de réplicas que no encuentra ningún candidato admisible al 2 % es '+f(100*b['min_rate'][16]/b['total'])+' %. En outcomes.json y resampling.json se registran las bandas, el cambio de ganador y el efecto de omitir cada ventana.')
 header('6. Dónde se pierde la calidad')
 d=load('contrast')
 pr('Cambié solo la matriz de salida y conservé exactamente los estados finales de la muestra principal. Cuando todo lo demás está en BF16, la salida comprimida lleva la perplejidad de '+f(d['bf16_ppl'],4)+' a '+f(d['head_only_ppl'],4)+' ('+p(d['head_only_pct'])+'). Al recuperar la salida BF16 en los candidatos, su carga aumenta en '+f(d['delta_bytes']/1e6,2)+' MB. Estas variantes de diagnóstico quedan fuera del barrido principal.')
 table('Tope inicial','PPL comprimida','PPL con salida BF16','Efecto de comprimir salida','Ventanas a favor de BF16','Interacción en nats')
 for u in d['diagnostics']:
  row(f(u['budget'],1),f(u['ppl_both'],4),f(u['ppl_restore_head'],4),p(u['pct_head_effect']),str(u['windows_in_favor_bf'])+'/8',f(u['I'],5))
 pr()
 pr('La columna de efecto compara la salida comprimida con la salida BF16 sobre el mismo estado. El término de interacción es la diferencia entre el efecto en pérdida logarítmica de comprimir la salida con el resto comprimido y el mismo efecto con el resto en BF16. En contraste.md se demuestra la descomposición exacta. La parte anterior a la salida incluye los embeddings. No se pueden separar estos de los 28 bloques mediante esta prueba.')
 pr()
 pr('A 3,9 bits, ni siquiera restaurar la matriz BF16 completa al final reduce la perplejidad por debajo de '+f(1.02*r['ppl'],4)+'. Hay que revisar el reparto de precisión antes de esa proyección si se mantiene la misma familia de técnicas.')
 header('7. Exploración posterior entre 3,9 y 4,0')
 v=load('refine')
 x1=v['main']['models']
 x2=v['extra']['models']
 lab=['3,9 · Atención','3,9 · Intercambio','3,925','3,950','3,975']
 pr('Tras ver la curva primaria se localizaron los cambios de 3,9 a 4 en los bloques 24, 25 y 26, numerados desde cero. El estudio complementario contiene dos nuevas asignaciones al mismo tope y tres tasas intermedias. Las primeras comparten con el modelo de cuatro bits los 22 primeros bloques y el último. Atención prioriza esta operación en todos los bloques restantes. Intercambio altera el orden relativo de prioridad de los bloques 23 y 25. Las tasas intermedias incorporan las mejoras de 3,9 a 4 en orden de profundidad. Estas pruebas no sustituyen los resultados de la rejilla fijada de antemano.')
 table('Variante','Bits reales','GB','PPL principal','Variación','PPL adicional','Variación','<2 % ambas')
 for name,z,u in zip(lab,x1,x2,strict=True):
  row(name,f(z['bpw'],6),f(z['bytes']/1e9,3),f(z['ppl'],4),p(z['pct']),f(u['ppl'],4),p(u['pct']),'Sí' if max(z['pct'],u['pct'])<2 else '—')
 pr()
 pr('Al cambiar la prioridad de los bloques 23 y 25, se quitaron aproximadamente 54,23 MB al primero y se añadieron 54,18 MB al segundo. Una pequeña parte del resto se usó en el 26. El archivo completo ocupa '+format(x1[1]['savings_vs_original39_bytes'],',').replace(',','.')+' bytes menos. Frente a la versión original de 3,9, la variación de PPL fue '+p(x1[1]['pct_vs_original39'])+' en la primera muestra ('+str(x1[1]['wins_vs_original39'])+'/8 ventanas favorables) y '+p(x2[1]['pct_vs_original39'])+' en la segunda ('+str(x2[1]['wins_vs_original39'])+'/8). Es una comparación de repartos completos. No establece por sí sola el efecto causal aislado del bloque 25.')
 pr()
 pr('Los cinco modelos se compararon con los mismos controles originales de cada lote. El archivo refine.json informa de los límites superiores simultáneos de cada lote con las tasas exploratorias incluidas. Ese ajuste no corrige la elección a posteriori del diseño. El recorrido complementario repitió también el candidato de 4,0 y obtuvo una diferencia máxima de '+format(max(q['duplicate_max'] for q in v.values()),'.4g')+' nats por posición respecto del recorrido principal. Los límites de tamaño y las decisiones exactas se documentan en extra_plan.json.')
 header('8. Verificación y límites')
 pr('El barrido compartió únicamente prefijos de decisiones idénticos. En el barrido principal bastaron '+str(w['body_equivalents'])+' evaluaciones de bloque de las 448 que habrían requerido las ejecuciones por separado. Es un ahorro de trabajo aritmético en el barrido. No se midió una aceleración industrial. Al reconstruir desde sus flujos individuales los pesos del modelo de menor PPL y repetir 128 posiciones por separado, las 128 predicciones coincidieron y la máxima desviación de pérdida fue '+format(re['max_diff'],'.4g')+' nats. El verificador independiente comprobó los 16 presupuestos enteros y sus decisiones internas.')
 pr()
 pr('Se redujo el tamaño de los lotes tras un agotamiento de memoria y se retomaron los cálculos desde estados completos. README.md describe los cambios técnicos y la regeneración. No hay medición directa de VRAM, julios ni velocidad de servicio. No se probaron código, razonamiento, multilingüismo ni seguimiento de instrucciones. Ningún aumento de PPL equivale directamente a una pérdida porcentual de inteligencia.')
 header('9. Novedad y decisión')
 pr('Mantendría privado el trabajo y no solicitaría una patente amplia por el barrido. [GLQ](https://pypi.org/project/glq/0.8.44/) ya combina E8 y tasas fraccionarias, [GAMMA](https://arxiv.org/abs/2605.18475) explora presupuestos múltiples y [EP4835741A1](https://patents.google.com/patent/EP4835741A1/en) describe asignaciones por capas. [Nautilus](https://adalabucsd.github.io/papers/2022_Nautilus_SIGMOD.pdf) también comparte cómputos entre candidatos y [MorphServe](https://juncheng.seas.harvard.edu/papers/mlsys26-morphserve.pdf#page=16) estudia el orden de sustitución de las capas. Los anexos Propiedad.md y Prefijos.md explican por qué la prioridad científica y la libertad de explotación siguen abiertas. La búsqueda es preliminar. No se ha publicado ni depositado nada.')
 pr()
 pr('El siguiente experimento útil sería comparar a los mismos bytes el orden de promociones por profundidad con uno aprendido por sensibilidad, en más documentos reservados y otra familia. Para justificar una aplicación industrial habría que medir también el tiempo real de búsqueda, la memoria de trabajo y la latencia de servicio contra un motor optimizado.')
 return '\n'.join(text)+'\n'
if __name__=='__main__':Path('WeightLab_11_Orbitas.md').write_text(report())
