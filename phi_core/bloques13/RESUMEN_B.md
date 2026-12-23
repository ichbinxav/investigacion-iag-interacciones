# Bloques B: PHI-74/76, 88/91, 92/94, 130/132 y 133/135

**Son reconstrucciones nuestras.** Los programas originales no existen. Los supuestos se fijaron antes de ejecutar, están en la cabecera de cada programa y se publican todas las variantes. Ninguna cifra absoluta del documento sale igual, y no se ha ajustado nada para que salga.

| Bloque | Documento | Medido | ¿Efecto real? | Frente al rival fuerte |
|---|---|---|---|---|
| 74–76 | +25,0 % protegido, +10,1 % compartido | +23,5 a +25,0 % y +8,1 a +10,0 % | Sí, y es una pérdida | Pierde: una sola búsqueda guardada gasta de 8 a 37 veces menos que la base |
| 88–91 | 1.015.333 actualizaciones (−0,85 % si el total era 1.024.000) | −1,5 a −7,2 % genérica; −1,9 a −10,2 % diferencial | Sí: quitan poco | Pierde: 4.512 sumas acumuladas dan el resultado exacto |
| 92–94 | 249 fijo, 221 adaptativo | 278–371 fijo fuerte, 171–328 adaptativo (umbrales) | **Sí** | **Gana** en consultas: 12 de 12 en las seis variantes, de 1,5 a 38,6 % menos |
| 130–132 | 4.994 consultas, con oráculo | 2.420 (2 letras) y 4.120 (3 letras), con oráculo | Sí, es L* | Con cota de estados correcta no hace falta oráculo |
| 133–135 | 14/36 adaptativo, 12/36 azar | 16,2–17,5 y 14,8–15,5 de 36 | Sí: casi como el azar | **Pierde: otro ajuste acierta 26,5–34,0 de 36 con los mismos datos** |

## 74–76: cooperación y memoria (`phi074_076_cooperacion.py`)
- El inventor experimental no ganó ni una vez en ningún reparto. Compartir solo devuelve parte de lo perdido.
- En el documento se comparte 11.688 / 19.569 = 0,597. El inventor nuevo tiene 3 operaciones comunes de 5 (0,600). Esto **explica** la cifra, pero no prueba que el original fuera así.
- Tiempo: compartido entre 1,6 y 1,9 veces la base (documento 1,38). El portátil estaba cargado; los tiempos son orientativos.
- **Demostración.** La base no repite evaluaciones. Si el experimental no gana, hay que pagar las C0 suyas, compartidas o no. Luego C0 <= C_compartido <= C0 + piso((C0-1)/r). Compartir nunca baja de la base si el experimental no gana. Comprobado en cada problema.
- **Memoria.** Las tareas piden prefijos de la misma búsqueda, así que guardarla cuesta el máximo de los C0 y no la suma. Con hueco limitado, quedarse las K primeras gana a LRU: 64 % frente a 30 % de ahorro con K=200 en programas cortos. Con tareas largas y K=200 o 1.000, LRU ahorra 0 %. «Admitir a la segunda» no mejoró a LRU en ningún caso.
- No probado: utilidad compartida (PHI-76) como criterio aprendido.

## 88–91: cotas (`phi088_091_cotas.py`)
- **Demostración.** Con usos 0 o 1, |a_i-a_j| <= a_i+a_j. Lo ya leído es igual en ambas cotas, luego L_diferencial >= L_genérica siempre. 0 violaciones en 20.000 casos.
- Es mejor, pero aquí apenas importa: se leen casi las 4.000 tareas. La interpretación de 256 x 4.000 es un supuesto nuestro.
- El primer intento falló una comprobación en la cota constante; con tolerancia 1e-6 en lugar de 1e-9 (redondeo) pasa en todas.

## 92–94: certificación adaptativa (`phi092_094_adaptativa.py`)
Consultas medias de 400 (12 semillas):

| Estrategias, cota | Azar | Fijo fuerte | Adaptativo | Mínimo de cualquier método |
|---|---|---|---|---|
| umbral, exacta | 381 | 278 | **171** | 106 |
| umbral, ajustada | 393 | 344 | **270** | 238 |
| umbral, 3 veces holgada | 397 | 371 | **328** | 322 |
| al azar, exacta | 391 | 329 | **304** | 165 |
| al azar, ajustada | 397 | 378 | **364** | 326 |
| al azar, 3 veces holgada | 399 | 390 | **384** | 378 |

- La mejor regla es: leer donde sea mayor B_k x (estrategias vivas que no coinciden con la que va ganando). La fórmula n0·n1 del documento queda algo peor en las seis variantes.
- **Demostración del mínimo.** Si para algún i es L_ij < 0, un adversario pone cada d_k no leído en su peor extremo, compatible con |d_k| <= B_k, y entonces i gana a j. Así que ningún método puede certificar j sin L_ij >= 0 para todo i. Elegir las lecturas mínimas que lo cumplen es un programa entero, y su relajación lineal da una cota inferior válida incluso para quien ya sepa la respuesta. Supone que no se sabe nada más de los d_k.
- **Coste.** Solo compensa si consultar es caro. Una medida nuestra anterior (`phi/refutar_2/r3_salida.txt`) lo pone en más de 17 a 72 microsegundos por consulta. Certifica al ganador en esas 400 tareas, no en tareas nuevas.

## 130–132: estados invisibles (`phi130_132_automatas.py`)
Consultas en 40 autómatas de 7 estados:

| | 2 letras | 3 letras | Correctos |
|---|---|---|---|
| L* clásico + oráculo | 2.420 | 4.120 | 100 % |
| Rivest-Schapire + oráculo | 1.770 | 3.021 | 100 % |
| **Rivest-Schapire + método W, cota 7, sin oráculo** | 2.231 | 4.435 | 100 % |
| Lo mismo, cota 9 | 7.172 | 27.529 | 100 % |
| Lo mismo, cota 5 (falsa) | 1.235 | 2.097 | 7,5 % y 10 % |
| 100 palabras al azar | 5.905 | 7.695 | 94,5 % y 94 % |

- Probar que hay **al menos** 7 estados es barato: unas 22–23 consultas, conociendo ya las palabras adecuadas.
- **Demostración: probar que no hay más es caro.** A una máquina de n estados se le pueden añadir k estados que solo cambian una salida tras leer una contraseña de k letras desde un estado q. Hay p^k contraseñas. Una palabra de l letras contiene como mucho l bloques de k letras. Descartarlas todas exige al menos p^k letras. Sin cota de estados, ningún número finito de consultas basta.
- L*, Rivest-Schapire y el método W son conocidos. PHI-132 (campos continuos) no se ha probado aquí.

## 133–135: dimensión oculta (`phi133_135_dimension.py`)
Aciertos por cada 36, medidos en 144 sistemas por nivel de ruido:

| Ruido | Regresión, adaptativo | Regresión, azar | **Ruido en la salida (OE), azar** | Hankel, azar |
|---|---|---|---|---|
| 0,0001 | 17,5 | 15,5 | **34,0** | 33,0 |
| 0,001 | 17,5 | 15,2 | **31,0** | 29,0 |
| 0,01 | 16,2 | 14,8 | **26,5** | 24,5 |

- **En nuestra reconstrucción el fallo no son los experimentos: es el modelo del ruido.** La regresión usa salidas ruidosas como si fueran exactas y añade dimensiones de más (63 a 80 veces de 144). Es la explicación probable del 14/36, no una prueba sobre el original.
- Elegir experimentos por desacuerdo no da ventaja demostrada: p = 0,17, 0,12 y 0,38 con regresión; 0,69, 0,29 y 0,73 con OE.
- Predecir bien no es entender (PHI-134): con ruido 0,0001 la regresión al azar se equivoca de dimensión en 82 de 144 y su error mediano es 0,0032 %.
- **Límite demostrado.** Sea delta la distancia, en unidades de ruido, entre las salidas del sistema y las del mejor modelo con una dimensión menos. Por Neyman-Pearson, ninguna prueba baja el peor de los dos errores de Phi(-delta/2). Con delta < 2 es al menos un 16 %. Les pasa a 6, 15 y 35 de los 96 sistemas de dimensión 2 o 3, según el ruido. Esos no son un fallo del método.
- Con delta >= 10, OE acierta 82 de 83, 66 de 67 y 48 de 48.
- Límites: sistemas lineales, polos reales, dimensión 1 a 3 y arranque desde reposo. OE + BIC es identificación de sistemas clásica.

## Para el núcleo
1. **OE + BIC** como lenguaje de estado oculto continuo, avisando «no se puede distinguir» cuando delta es pequeña.
2. **Rivest-Schapire + método W** para estado oculto discreto, declarando siempre la cota de estados.
3. **Selector adaptativo** contra el líder, solo cuando consultar sea caro.
4. **Una búsqueda guardada y reanudable** entre problemas, en vez de inventores en paralelo.
5. No meter: cooperación 4:1, cotas genéricas ni elección de experimentos por desacuerdo de regresiones.

## Repetir
`python -W ignore -I -B programa.py`. El de 74–76 va por partes (`cooperacion`, `memoria`): junto pasó de 55 s y se cortó tras acabar la primera parte, por eso hay dos salidas. El de 133–135 lleva el ruido como argumento (`1e-4`, `1e-3`, `1e-2`), se para a los 48 s y continúa al relanzarlo. Salidas en `salida_*.txt` y `datos_phi133_135_*.csv`.
