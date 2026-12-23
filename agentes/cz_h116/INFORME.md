# H116: certificados, cierre, cota, cancelación, separación, transferencia y protección

## Conclusión
Las pruebas que he revisado son correctas dentro de sus condiciones y los resultados se repiten. El ahorro publicado del 66,57 %
se mide contra un rival flojo: 50,4 % queda si el método anterior también comparte prefijos. Un rival clásico (método H de
pruebas de conformidad con mejor árbol de acceso) gasta otro 7,3 % menos y no pierde en ninguno de los 400 mundos nuevos.
Casi todo el gasto viene de no saber cuántos estados hay: con el número exacto, el mismo programa gasta un 80 % menos.

## 1. Repetición
- 41 de 41 archivos de resultados tienen la misma huella SHA-256. De ellos, 40 los he vuelto a generar (Python 3.11).
  `out/prior_finite.json` no lo genera ningún programa entregado, así que sus dos fallos (mundos 183 y 198) quedan sin repetir.
- 800/800 certificados, 338.268 consultas frente a 1.011.915. Mi comprobador, escrito desde el texto de COTA.md, acepta
  800/800, rechaza 800/800 con una salida alterada y 800/800 al subir la cota de 7 a 8.
- Al quitar la palabra más larga rechaza 448 de 800. En las otras 352 esa palabra sobraba; no es un fallo.

## 2. Pruebas revisadas
- CERTIFICADO (comparar dos programas conocidos): correcta. Es una bisimulación, como mucho 676 pares.
- CIERRE (W, con cota N): correcta. COTA (identificadores compartidos): correcta; también lo es la minimalidad del modelo.
- CANCELACION: correcta la cota (f+1)L+f. Mi mentiroso exhaustivo (1.327 historias, f<=3, L<=3 salvo f=3 con L=3)
  no logra ningún error y alcanza la cota en todos los casos.
- SEPARACION: correcta para las cuatro plantillas de H115 (leído su código). Pero la diferencia está en trocear la entrada:
  la plantilla `fold` de H115, si recibe a, b, c por separado, devuelve cba. No es un salto de capacidad de cálculo.
- Todo depende de dos hipótesis externas: historial fiel y N verdadero. CIERRE y COTA se parecen mucho a los métodos W y HSI
  de pruebas de conformidad de autómatas (lo digo de memoria, sin internet). Novedad: sin comprobar.

## 3. Mundos nuevos (semillas 912340001 y 912350001, 400 mundos, N=7, los 400 modelos exactos en todos los brazos)
| Método | Consultas | Símbolos de entrada | Átomos de salida |
|---|---:|---:|---:|
| Cierre anterior | 516.013 | 3.770.066 | 80.395.268 |
| Anterior compartiendo prefijos (recuento posterior) | 349.256 | 2.708.057 | 70.183.367 |
| Compacto de H116 | 173.174 | 1.344.266 | 18.632.769 |
| Rival H + árbol de acceso | 160.506 | 1.250.518 | 16.383.391 |
| Compacto sabiendo el número exacto de estados | 34.555 | 183.649 | 1.016.091 |

- Compacto frente a anterior: 66,4 % menos (IC95 65,2 a 67,6). Frente al anterior con prefijos: 50,4 % (48,4 a 52,4).
  Mi criterio pedía 50 %: lo cumple por poco y el intervalo cruza ese valor.
- Rival frente a compacto: 7,3 % menos consultas (5,9 a 8,7); 31,7 menos por mundo (25,1 a 38,9). Gana 268, empata 132, pierde 0.
  Usa la misma inducción de H116; solo cambia qué preguntas certifican. Planear cuesta algo más de CPU.
- Con 7 estados reales (sin margen) el compacto gasta más que el método anterior: 85,0 frente a 70,9 por mundo (50,8 con prefijos).
- Con 3 estados reales y N=7 gasta 1.014 por mundo; con N=3, 45,5. El coste crece de forma exponencial con N menos m.

## 4. Precio del certificado y solidez
- Preguntas al azar, sin certificado (200 mundos): exactos 105/200 con 50 consultas, 182/200 con 100 y 189/200 con 200.
  El compacto gasta 419 de media en ese lote y llega a 200/200 con certificado. Falla sobre todo "diferencia tardía" (29/40 con 200).
- 1.656 mutantes hondos no equivalentes de hasta 7 estados (50 modelos): ninguno supera las pruebas del compacto ni del rival.
  Si se certifica con cota 6, se escapan 435 (26 %). La cota falsa es un riesgo real.
- 329 de esos mutantes (20 %) se descubren por una sola palabra: con lecturas mentirosas no basta leer cada palabra una vez.

### Prueba de la condición H usada por el rival
Se eligen m representantes separados dos a dos. Se observan sus formas y las de todo camino que sale por una arista ajena al árbol,
hasta k=N-m pasos más. Cada nodo se separa de los representantes y de los antepasados de su camino que tengan otro estado.
Si la máquina real difiriera, se toma el representante y el camino más corto hasta una forma distinta. Ese camino tiene al menos
k+1 aristas. Los m representantes y los primeros k+1 nodos suman N+1, así que dos caen en el mismo estado real.
Dos nodos que caen juntos no están separados y tienen el mismo estado en el modelo. Si uno es representante, el resto del camino
desde él es más corto; si son dos nodos del camino, se corta el trozo intermedio. En ambos casos hay contradicción. Por tanto coinciden.

## 5. Cancelación y protección
- 251.536 frente a 418.560 lecturas es solo la cuenta 3L+2 frente a 5L; no depende de los programas.
- `wrap` pone los errores al principio, el caso más barato. El proyecto lo avisa.
- Protección: repetidos 5.234 historiales y 1.000 episodios (108.157 frente a 169.962 rondas). Con semillas nuevas, 112.768 frente a 177.338.
- Rival con un resumen SHA-256 fiable guardado aparte: 87.986 rondas con dos fallos (22 % menos) y 44.256 sin fallos
  (frente a 110.797, 60 % menos). Necesita una hipótesis más: que el resumen no esté dañado. La comparación no es de igual a igual.

## 6. Generador y transferencia
- El emisor aprendido G3 da lo mismo que una función manual de una línea: 120/200 y 7.801 consultas en ambos.
- Banco T: con memoria 11/21, desde cero 11/21, y las mismas 14.604 consultas. Sumando las 4.976 de las lecciones, la memoria sale peor.
  Solo baja los candidatos probados (472 frente a 613).
- Banco L: 16/19 se repite. Las 16 caben exactamente en el lenguaje de seis señales que puso el diseñador; las 3 restantes, no.
  Una tabla completa de 64 firmas, sin buscar registros mínimos, acierta las mismas 16.
- 60 tareas nuevas al azar dentro de ese lenguaje: 60/60, igual que la tabla. De 12 tareas mías pensadas para quedar fuera,
  resuelve una (quitar los extremos, que sí cabía) y se abstiene en 11, sin aceptar nada falso.

## 7. Para una IAG
Útil: abstenerse si no se cierra la prueba, guardar un historial comprobable por otro programa, usar cada discrepancia como experimento
nuevo y repartir un presupuesto global de errores. No útil tal cual: exige mundos deterministas, reinicio en cada consulta,
pocos estados y una cota verdadera; el coste es exponencial en el margen. No hay ahorro por memoria entre tareas ni invención de lenguaje:
lectura por posiciones, cinta y señales las puso el diseñador.

## 8. Límites de esta revisión
Mundos nuevos, pero de los mismos generadores de H116. El árbol de acceso y la estrategia voraz no son óptimos demostrados.
No he medido CPU de forma comparable (máquina compartida) ni palabras muy largas que ahorren reinicios.
Los intervalos remuestrean mundos y no cubren otras familias.

Programas: propio.py, rival.py, p1.py a p7.py, resumen_p2.py. Criterio previo: CRITERIO.txt. Datos: datos/, p2_resumen.json, p3 a p7.json.
