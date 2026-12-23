# Intento de refutación de 12 afirmaciones de COGNITION ZERO

Clave `refutar`. Las afirmaciones son de los otros agentes, no solo del autor. El criterio se escribió antes de medir (`CRITERIO.txt`). Lo que se añadió después lleva la marca "posterior". Los intervalos son del 95 % por mundo.

## Resultado

**Caen 3, valen con matices 3 y se mantienen 6.** Las seis que se mantienen son demostraciones o admiten una. Lo que cae o se matiza son medidas de las que se había sacado una conclusión general.

| N.º | Afirmación | Veredicto | Motivo |
|---:|---|---|---|
| 1 | H140: dos estímulos fijos bastan, uno no, y con f lecturas falsas hacen falta 3f+2 | Se mantiene | 2.632 firmas distintas con evaluador propio; minimax exacto 2, 5, 8, 11, 14, 17 para f = 0 a 5 |
| 2 | H140: lo más barato es el perezoso o el plan de 2, y elegir preguntas aporta poco | **Cae** | Elegir la trayectoria del panel cuesta 179,4 frente a 193,1 y 192,0 |
| 3 | H105: ninguna cadena de las 13 operaciones es biyectiva y no afín | Se mantiene | Prueba releída; 0 casos entre 8,7 millones de funciones alcanzables |
| 4 | H105: los 51 casos dudosos son afines en toda longitud | Se mantiene, y se amplía | Dos métodos propios coinciden en 400 de 400; además los 51 se escriben con operaciones de H91 |
| 5 | H99: acumular el producto de grafos ahorra un 27,8 % | Con matices | Depende del precio de la pregunta de equivalencia, que se contaba gratis |
| 6 | H98: 16 lecturas al azar son una defensa barata y general | Con matices | Solo si el programa falso se equivoca en al menos un 17 % de las entradas |
| 7 | H90: hacen falta n² consultas por acción | Se mantiene | Prueba releída y fuerza bruta en casos pequeños |
| 8 | H116: el plan de tipo H certifica con cota N | Se mantiene | Ninguna máquina falsa pasa en cuatro familias recorridas enteras |
| 9 | H110: 27 preguntas recuperan cualquier fila de 64 | Se mantiene, ahora demostrado | Prueba finita para las 2^64 filas |
| 10 | H80: identificar del todo bajo demanda no deja margen | Con matices | Cierto con 40 tareas; con 8 o menos sobra entre un 12 y un 68 % |
| 11 | H74: reutilizar el plan y comprobarlo al ejecutarlo, "80 %, todos óptimos" | **Cae** | Con metas a 6 pasos o más, reutiliza un 1 % |
| 12 | H81: un aprendiz sin práctica previa gana a la transferencia con su aprendizaje | **Cae** | Solo gana si sabe que el grupo tiene exactamente 4 reglas |

## Las que caen

### 2. H140: elegir preguntas sí aporta cuando preguntar es gratis

El perezoso leía las ocho trayectorias del panel en orden. Mi variante mira los estados que ya conoce y avanza por la trayectoria que da más información por lectura. No impone ningún valor. 200 redes nuevas (8800000–8800199), 8 estados x 8 pasos, tarifa del autor.

| Método | Coste por red | Ahorro | Diferencia con el perezoso |
|---|---:|---:|---:|
| Perezoso en orden | 193,1 | 83,24 % | 0 |
| Plan fijo de 2 | 192,0 | 83,33 % | -3,1 a +0,9 |
| Perezoso, un paso de cada trayectoria | 188,8 | 83,61 % | -5,8 a -2,8 |
| **Perezoso que elige trayectoria** | **179,4** | **84,43 %** | **-15,2 a -12,2** |
| Un estímulo impuesto y luego elegir | 195,0 | 83,07 % | +0,4 a +3,4 |

- Baja un 7,1 % frente al perezoso y un 6,6 % frente al plan de 2 (-13,7 a -11,5). El criterio pedía un 5 %.
- Gana al perezoso en 188 redes, empata en 4 y pierde en 8. Las lecturas para aprender bajan de 65,1 a 51,4 (un 21 %).
- Lo que no compensaba era pagar 16 valores impuestos por experimento, no elegir.
- Límite: hay que poder alternar entre las ocho trayectorias. Es otro panel sintético con la ley dentro del catálogo.

### 11. H74: el 80 % venía de tareas de menos de un paso

Repetí la idea con programa propio. En su mundo sale 79,5 %, todos óptimos. Pero sus planes miden 0,8 pasos de media. Con una sola meta y planes más largos (200 mundos por fila, 1 transición cambiada):

| Mundo | Pasos medios | Reutilizado | Óptimo entre lo reutilizado | Reutilizado con 6 pasos o más |
|---|---:|---:|---:|---:|
| Mapa de 16, tres colores (el suyo) | 0,8 | 79,5 % [77,5; 81,6] | 100 % | sin casos |
| Mapa de 64, meta única | 3,0 | 32,4 % [30,6; 34,3] | 98,0 % | 0 de 13 |
| Mapa de 256, meta única | 3,9 | 10,5 % [9,6; 11,3] | 93,4 % | 0,7 % de 404 |
| Rejilla 15 x 15, meta única | 9,6 | 6,5 % [6,0; 7,0] | 89,1 % | 1,3 % de 7.860 |

- **La causa no es el cambio del mundo, es reconocer dónde se está.** Lo que se ve a dos pasos es igual en casi todas las casillas.
- *Posterior:* si el agente sabe qué estado antiguo corresponde al actual, reutiliza el 98–100 % con un cambio, el 95–99 % con 4 y el 80–95 % con 16 en esos tres mundos grandes. La idea se salva con buena localización.
- Aun así, "todos óptimos" falla: en la rejilla con el origen conocido solo son óptimos el 94,8 / 78,1 / 54,2 % con 1, 4 y 16 cambios.
- A favor: tras un plan fallido la meta siguió siendo alcanzable siempre.

### 12. H81: la ventaja del aprendiz sin práctica dependía de un dato exacto

`cz_h75_h82` daba por refutada la ventaja de practicar antes, con 22,06 consultas frente a 24,94. Ese rival sabe que las acciones salen de un grupo de **exactamente 4** reglas. 200 mundos nuevos, 6 acciones, su mismo programa cambiando solo ese número:

| Tamaño que supone el rival | Rival conjunto | Transferencia + aprendizaje | Diferencia |
|---|---:|---:|---:|
| 4 (el verdadero) | 21,66 | 24,84 | -3,18 [-3,76; -2,60] |
| 5 | 26,20 | 24,84 | **+1,36 [0,96; 1,78]** |
| 6 | 26,75 | 24,84 | **+1,92 [1,51; 2,33]** |

El frío publicado gasta 30,23. Con el grupo mal acotado, practicar antes vuelve a ganar. La transferencia recibe las cuatro reglas para practicar, así que conoce el tamaño; con la misma premisa exacta sigue ganando el rival.

## Las que valen con matices

### 5. H99: contar pertenencias con un docente gratis no mide aprendizaje

La pregunta de equivalencia ("¿es esta la máquina?") se contaba a coste cero. Un aprendiz sin memoria que casi solo hace esas preguntas (fusión de estados RPNI con contraejemplos) aprende con **7 pertenencias por mundo**, frente a 128 del método con memoria. 180 mundos nuevos; L es el precio de una equivalencia. La etiqueta del contraejemplo es gratis para todos.

| L | Memoria acumulada | Árbol en frío | RPNI en frío | Ahorro de la memoria frente al mejor frío |
|---:|---:|---:|---:|---:|
| 0 | 128,0 | 205,0 | **7,0** | pierde por 18 veces |
| 1 | 147,6 | 234,7 | 147,7 | 0,0 % [-4,6; 4,2] |
| 2 | 167,2 | 264,4 | 288,3 | 36,8 % [34,6; 38,8] |
| 5 | 226,1 | 353,5 | 710,3 | 36,0 % [33,8; 38,2] |

- Con precio 2 o más, la memoria gana con claridad, más de lo publicado. El 27,8 % contaba también la etiqueta del contraejemplo.
- El mismo problema afecta al 65,60 % del autor. **Toda cifra de L\* debería llevar el precio de la equivalencia.**

### 6. H98: 16 lecturas no son una regla general

Probabilidad exacta de no ver el fallo, con 121 entradas:

| Entradas en que falla el programa | 16 lecturas | 32 | 64 |
|---:|---:|---:|---:|
| 1 | 86,8 % | 73,6 % | 47,1 % |
| 6 (5 %) | 41,9 % | 15,1 % | 0,9 % |
| 12 (10 %) | 16,7 % | 2,0 % | 0,0 % |
| 24 (20 %) | 2,2 % | 0,0 % | 0,0 % |

- Para dejar pasar como mucho un 5 % hacen falta 20 entradas malas de 121.
- El 2,6 % publicado sale de que en ese banco 335 de 425 programas falsos fallan en más del 20 % de las entradas. En los 13 que fallan en menos del 5 %, se cuela el 64 %.
- Lo correcto es elegir las lecturas según el error que se tolera: unas 3/p para detectar una fracción p.

### 10. H80: identificar del todo depende de cuánto se vaya a usar

- Con las 40 tareas del autor se mantiene. Una política que conoce los usos futuros gasta 15,36 frente a 15,45 (-0,6 %, intervalo de -0,23 a +0,07; 200 mundos). Esa política es aproximada, no el óptimo.
- *Posterior:* con pocas tareas gana preguntar solo lo necesario para lo pedido, sin identificar la regla entera.

| Tareas | Identificar del todo | Solo lo pedido | Diferencia |
|---:|---:|---:|---:|
| 1 | 8,85 | 2,87 | -67,6 % |
| 2 | 12,33 | 5,40 | -56,2 % |
| 4 | 14,49 | 9,28 | -36,0 % |
| 8 | 15,27 | 13,39 | -12,3 % |
| 16 | 15,43 | 15,60 | +1,1 % (el intervalo toca el cero) |
| 40 (otro lote) | 15,37 | 16,53 | +7,5 % |

El cruce está hacia 16 tareas, unos 14 usos por acción de media. La regla útil es: identificar del todo solo lo que se espera reutilizar bastante.

## Las que se mantienen

- **1.** El minimax permite tres respuestas por ronda (cada valor posible y uno ajeno) y da 3f+2 exacto hasta f = 5. Para todo f, la cota superior es repetir cada estímulo hasta f+1 votos iguales; la inferior es la del autor.
- **3.** Ninguna de las 13 operaciones alarga una palabra; por eso, si una acorta o junta dos, la cadena ya no puede ser biyectiva. Esa era la vía por la que esperaba tumbarla. La enumeración (2,2 millones de funciones con n = 3 y 6,5 con n = 4) no es completa: es un control, la prueba no depende de ella. Con n = 3 aparecen las 1.344 biyecciones afines posibles y ninguna más.
- **4.** Se cierra algo que `cz_h101_h115` dejó sin comprobar: **los 51 casos sí se pueden escribir en H91**, con cadenas de hasta 4 operaciones (19 son la identidad, 19 invertir bits y 13 usan `gray` o `prefixxor`). La igualdad está comprobada en toda longitud. No son instrucciones nuevas.
- **7.** Cada combinación de valores no vista admite otra regla. Fuerza bruta: todas las reglas con n = 2 (30 y 81) y 20 de 39.364 con n = 3 necesitan n². Los excesos de 0,7 / 1,5 / 8,5 / 11,1 % y el total de 37.742 se repiten.
- **8.** Prueba releída sin huecos. Además recorrí todas las máquinas de cuatro familias pequeñas (4.096, 6.561, 117.649 y 390.625) para 132 candidatos: ninguna no equivalente cumple el historial, ni con el plan H ni con el compacto. Sigue exigiendo que la cota N sea cierta.
- **9.** Cada grupo de columnas se despeja de mayor a menor y sus pesos dan sumas distintas; comprobado para los 27 grupos. *Posterior, un riesgo:* con un solo conteo equivocado en ±1, avisa el 87,7 % de las veces y da una fila falsa sin aviso el 12,3 % (4.000 filas). El híbrido de H110 necesita conteos exactos o una comprobación aparte.

## Qué cambia para una IAG

1. **Elegir vale la pena si la elección es gratis.** Primero elegir entre lo que ya hay que mirar; imponer experimentos, solo si es barato.
2. **La memoria de planes necesita saber dónde está el agente.** Ese es el cuello de botella, no el cambio del mundo.
3. **Identificar del todo o solo lo pedido depende del uso esperado.** Con pocos usos, lo segundo.
4. **Todo ahorro debe decir el precio de cada tipo de pregunta.** Cambiar un precio de 0 a 2 da la vuelta al ganador en H99.
5. **Una garantía debe llevar su condición:** cota de estados, error mínimo detectable o tamaño del grupo.

## Límites

- Todo es sintético y con los generadores del autor, salvo en la prueba 11, donde son míos.
- En la 5 uso el árbol y la acumulación escritos por `cz_h90_h100`; en la 12, su programa equivalente de `cz_h75_h82`. Los fríos nuevos son míos.
- En la 6 no repetí los programas falsos: uso los datos guardados por ese agente y probabilidad exacta.
- La 2 solo está medida con paneles de 8 pasos.
- `resultados/t8.txt` se copió de la salida en pantalla, sin los tiempos.

**No revisadas por falta de tiempo:** ahorro de H65 y H66-B, cociente de H71 y bidireccional de H70, prueba ciega de H115 y palabra secreta, orden de H120, coberturas y caché de H118, preguntas sobre efectos y campos de H130, unión con memoria de H97 y calibración de H100.

Novedad de cualquiera de estos resultados: sin comprobar.

## Archivos

`t1.py` a `t12.py` (uno por afirmación), con `t4b`, `t7b`, `t10b`, `t10c` y `t12r` como complementos. Salidas en `resultados/`. Las rutas de los programas del autor se pasan como argumento.
