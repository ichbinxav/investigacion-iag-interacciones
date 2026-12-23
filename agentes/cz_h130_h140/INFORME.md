# H130 y H140: rivales, coste real y ley fuera del catálogo

Tarifa del autor en todo H140: 1 unidad por valor leído o impuesto. El criterio se escribió antes de medir (`CRITERIO.txt`). Lo añadido después lleva la marca "a posteriori".

## Lo principal

1. **El 79,60 % se repite exacto (28.204 frente a 138.240), pero no mide el mérito de la búsqueda activa.** Dos rivales sin búsqueda activa ahorran más.
2. **Bastan dos estímulos fijos, y menos es imposible.** El informe usaba tres y dejaba abierto si era el mínimo. Queda cerrado para esta gramática.
3. **Si la ley verdadera no está en las 2.632, el método da por cierta una ley falsa entre el 10 % y el 100 % de las veces**, según el tipo de ley.
4. En H130, preguntar bien gana al azar en 600 mundos nuevos. Las preguntas "sobre efectos" no ayudan: empeoran un poco.

## 1. Rivales del ahorro de H140

200 redes nuevas (semillas 50000-50199). Panel de 8 estados x 8 pasos. Medias por red.

| Método | Intervenciones | Lecturas | Coste | Ahorro | Diferencia con el activo (IC 95 %) |
|---|---:|---:|---:|---:|---:|
| Azar entre los mismos 192, con parada | 7,16 | 60,8 | 303,3 | 73,67 % | +63,5 a +71,7 |
| Azar con estímulos recién sorteados | 6,92 | 60,2 | 298,9 | 74,06 % | +59,4 a +66,9 |
| **Activo del autor** | 3,84 | 46,4 | 235,7 | **79,54 %** | 0 |
| Plan fijo de 3 del autor | 3,00 | 34,2 | 210,2 | 81,76 % | -27,3 a -23,7 |
| **Perezoso: sin experimentos** | 0 | 65,3 | 193,3 | **83,22 %** | -43,8 a -41,1 |
| **Plan fijo de 2 (nuevo)** | 2,00 | 32,0 | 192,0 | **83,33 %** | -45,3 a -42,1 |
| Enlaces conocidos de antemano | 1 | 16 | 160 | 86,11 % | -77,3 a -74,1 |
| Leyes conocidas de antemano (techo) | 0 | 0 | 128 | 88,89 % | -109,3 a -106,1 |

En las 120 redes originales salen 79,60 (activo), 73,40 (azar), 81,75 (plan de 3), 83,22 (perezoso) y 83,33 % (plan de 2).

- **Perezoso** es eliminación de versiones corriente. Usa los estados del propio panel, lee solo las salidas dudosas y descarta reglas. No impone nada y no comete errores mientras la ley esté en el catálogo. Lee más que el activo (65,3 frente a 46,4), pero se ahorra unos 61 valores impuestos por red. Si imponer fuera gratis, ganaría el activo.
- Conocer la gramática da casi todo: hasta el azar ahorra el 74 %. La búsqueda activa añade 5,5 puntos al azar y pierde 3,7 frente al perezoso. El criterio previo pedía ganar a los dos: **no lo cumple**.
- **El porcentaje depende del largo del panel.** Con 1, 2, 4, 8, 16 y 32 pasos el activo ahorra 7,9, 38,6, 63,2, 79,5, 89,2 y 94,4 %. Con un paso, el azar cuesta un 17-18 % más que leerlo todo. Conviene dar el coste fijo por red (107,7 unidades de aprendizaje), no el porcentaje.
- **Sin gramática no hay ahorro.** Si cada salida puede ser cualquier función de dos entradas de 128 valores, identificarla exige leer sus 16.384 casos: el que falte puede valer otra cosa. El panel solo tiene 64 lecturas por salida.

### Por qué dos es el mínimo (demostrado)

- *No basta uno.* Para cualquier estímulo, si x_i <= x_j, "copia i" y "mínimo(i,j)" responden igual. Si x_i >= x_j, lo hacen "copia i" y "máximo(i,j)". Una salida con copia, mínimo o máximo nunca queda identificada con una lectura, tampoco preguntando de forma adaptativa. Todas las redes del banco tienen alguna.
- *Bastan dos.* Estos estímulos dan 2.632 firmas distintas, comprobado con el evaluador del autor:
  - x = 2, 7, 23, 39, 52, 61, 66, 68, 75, 82, 83, 96, 111, 113, 120, 125
  - y = 124, 120, 117, 113, 110, 107, 104, 88, 68, 61, 43, 39, 35, 29, 25, 10
- Los órdenes deben ser opuestos por el mismo argumento. La búsqueda es un recocido simulado de minutos (`dos_estimulos.c`). Otras semillas quedaron en 1 o 2 choques.
- *Con f respuestas vectoriales falsas* el óptimo adaptativo pasa a ser **3f + 2** también aquí. Repetir cada estímulo hasta f + 1 votos iguales da la cota superior. La inferior es la prueba del propio H138, que he revisado y se traslada tal cual porque solo usa copia, mínimo y máximo.

## 2. La ley verdadera no está en las 2.632

Se cambia una de las 16 leyes. 200 redes por tipo (semillas 60000-60199). "Falsa" significa que queda una única regla y es incorrecta. El resto son avisos: ninguna regla encaja.

| Ley verdadera | Falsa, activo (IC 95 %) | Falsa, plan de 3 | Falsa, plan de 2 | Falsa, perezoso | Error de la ley falsa (activo) | Controles al azar hasta notarlo: mediana / p95 |
|---|---:|---:|---:|---:|---:|---:|
| Suma de +-4 a +-6 | 10,5 % (7,0-15,5) | 41,0 | 12,0 | 16,0 | 98,8 % | 1 / 1 |
| Media de dos | 11,0 % (7,4-16,1) | 95,5 | 13,0 | 16,5 | 99,1 % | 1 / 1 |
| Suma de dos | 19,5 % (14,6-25,5) | 11,5 | 47,5 | 8,5 | 96,9 % | 1 / 2 |
| Tabla arbitraria de un padre | 15,5 % (11,1-21,2) | 9,0 | 17,5 | 9,5 | 99,2 % | 1 / 1 |
| Mediana de tres | 36,5 % (30,1-43,4) | 100 | 100 | 41,0 | 68,6 % | 1 / 3 |
| Umbral: un tercero cambia min por max | 51,5 % (44,6-58,3) | 100 | 100 | 48,5 | 50,2 % | 1 / 5 |
| Mínimo de tres | 92,5 % (88,0-95,4) | 100 | 100 | 93,0 | 33,0 % | 2 / 7 |
| Lectura con ruido 1/20 | 86,5 % (81,1-90,6) | 97,0 | 93,5 | 92,5 | 9,0 % | 14 / 51 |
| Excepción en 1 valor de 128 | 99,5 % (97,2-99,9) | 99,5 | 97,0 | 97,5 | 1,6 % | 92 / 360 |
| Excepción en 1 par de 16.384 | 100 % (98,1-100) | 100 | 100 | 100 | 0,01 % | 10.139 / 45.984 |

- Según el criterio previo (más del 50 % de falsas), el método es **peligroso** en cinco de los diez tipos, en siete con el plan de 3 y en seis con el de 2.
- Los planes fijos baratos tienen un punto ciego. Con órdenes opuestos, el mínimo de tres se comporta igual que el mínimo de los dos extremos, y la mediana igual que una copia. Ahorran más y avisan menos.
- **Cuántos controles hacen falta.** Si la ley falsa yerra en una fracción p, para verla con un 95 % hacen falta ln(0,05)/ln(1-p): unas 8 lecturas si p = 1/3, unas 380 si p = 1/128 y unas 49.000 si p = 1/16.384. Al revés, c controles limpios solo garantizan un error menor de 3/c, aproximadamente.
- **Una excepción puntual no se descarta con ningún número pequeño de lecturas.** En el panel de 64 transiciones pasó inadvertida en el 55 % de los casos con 1/128 y en el 100 % con 1/16.384.
- *A posteriori, 100 redes por tipo.* Un control por salida sobre el panel cuesta 1,39 puntos de ahorro. El plan de 2 con dos controles cuesta 224 por red, menos que el activo (235,7), y deja sin ver un 37 % de leyes falsas frente al 54 % del activo sin controles. Es la media de los diez tipos; con otra mezcla cambia.

H140 dice que su garantía exige que la ley esté en el catálogo, y muestra una excepción en 77. No dice con qué frecuencia falla. Por eso "aprendió la ley" debe leerse como "eligió la única de su lista que encaja".

## 3. H130

**Repetición.** Se han ejecutado `run`, `audit`, `residual`, `field` y `spatial`. Las 15 huellas de `results/` coinciden. No he repetido `rediscovery`, `interop` ni `empirico`.

**600 mundos nuevos** (semillas 90000-90599), 16 posiciones de 64:

| Estrategia | Funciones exactas de 3.600 | Dif. por mundo con el activo (IC 95 %) | Recuentos totales por mundo |
|---|---:|---:|---:|
| Solo preguntas directas | 2.693 | **+0,030 (+0,008 a +0,050)** | 40,46 |
| Con preguntas sobre efectos (activo) | 2.675 | 0 | 40,49 |
| Máxima separación | 2.660 | -0,025 (-0,082 a +0,028) | 42,02 |
| Azar | 2.534 | -0,235 (-0,287 a -0,183) | 43,55 |
| Árbol de decisión voraz (mejor de sus posiciones) | 1.840 | -1,392 (-1,587 a -1,192) | 53,36 |
| Ajuste lineal de grado 1 o 2 (mejor) | 1.141 | -2,557 (-2,758 a -2,360) | 59,62 |

- Elegir entre árbol, grado 1 y grado 2 por validación cruzada tampoco mejora: 1.497 funciones como mucho.
- Favorable: el aprendiz de explicaciones mínimas supera con claridad al árbol y al ajuste lineal, y elegir preguntas supera al azar. En los 60 mundos publicados la ventaja sobre el azar (15 ganados, 39 empates, 6 perdidos) no era concluyente. Con 600 sí lo es.
- Desfavorable: las preguntas sobre efectos (H123) quitan 18 funciones de 3.600. Es poco, pero el intervalo no toca cero.
- El ahorro en recuentos es 36,7 % frente a leer una a una (36,09 % publicado) y solo **7,0 % frente al azar** con el mismo instrumento. Empezar sin prefijo cuesta 57,97 de 64. El prefijo de 16 publicado es el mejor de los probados (4, 8, 12, 16, 24, 32), aunque 12 queda cerca (42,0).
- Cada recuento devuelve seis números y mira muchas posiciones. El propio autor da 15.787 posiciones tocadas frente a 3.840: es ahorro de consultas, no de trabajo del sensor.

**Campo de 625 celdas.** La cota de 375 es correcta: 3 lecturas por cruz x 625 cruces / 5 cruces por celda. Vale para una entrada uniforme y un método que deba acertar siempre. En campos variados (24 x 24, 12 semillas nuevas por tipo):

| Campo | Ahorro del autor | Rival voraz (a posteriori) | Techo para cualquier método |
|---|---:|---:|---:|
| 10 % activo | 20,24 % | **24,22 %** | 35,42 % |
| 50 % activo | 1,13 % | 2,66 % | 6,77 % |
| 90 % activo | 20,18 % | **24,57 %** | 35,53 % |
| Bloques | 19,75 % | **24,07 %** | 30,60 % |

El rival lee el mismo patrón inicial y después la celda que toca más cruces sin decidir. El techo sale por programación lineal y vale incluso para quien conociera el campo. El 40 % solo existe en campos uniformes.

## 4. Trampas buscadas

- **Fuga de información:** ninguna encontrada. El aprendiz solo recibe respuestas y el generador está aparte.
- **Rival débil:** sí. El titular compara con leerlo todo. La tabla de H132 ya mostraba que el plan de 3 ganaba al activo, pero el 79,60 % se da para el activo.
- **Costes omitidos:** se dice que no se cuenta la CPU. No se dice que imponer valores pesa más que leer (7.280 frente a 5.564) y que evitarlo cambia el ganador.
- **Semillas:** los planes posteriores están declarados como exploratorios. En 200 redes nuevas todo se mantiene.
- **Generalidad:** las 983.040 predicciones correctas son consecuencia de haber identificado la ley, como admite el informe. No son 983.040 pruebas.

## 5. Para una IAG

**Útil**
- Conservar todas las explicaciones compatibles, leer solo donde discrepan y parar cuando coinciden.
- Aprender durante el uso: aquí sale más barato que experimentar aparte.
- Tratar el conjunto vacío como aviso de que falta vocabulario.
- Reservar parte del ahorro para controles al azar e informar del error máximo (3/c), no de "ley cierta".

**No útil o no demostrado**
- El catálogo lo pone una persona y aporta casi todo el ahorro.
- Las preguntas sobre efectos, en la forma actual.
- No hay prueba de escalado: el catálogo crece con el cuadrado de las entradas y H130 enumera 64 estados.

**Siguiente paso que propongo (idea):** cuando haya aviso o falle un control, ampliar la gramática por orden de tamaño y cobrar esa búsqueda. Ahí la elección activa podría ganar al perezoso.

## Sin comprobar

- Novedad de cualquiera de estos resultados. El plan de dos órdenes opuestos ya estaba en H138 para una gramática sin distancia absoluta.
- `rediscovery`, `interop` y `empirico` de H130, y los tiempos de CPU publicados.
- La cota temporal h + 8 de H138 y la reparación por cambio de ley de H139: leídas, no repetidas aquí.
- Leyes con memoria, varias leyes ajenas a la vez y ruido en más de una salida.

## Archivos

`rivales_h140.py`, `dos_estimulos.c`/`.py`/`.json`, `fuera_gramatica.py`, `controles_panel.py`, `rivales_h130.py`, `cota_campo.py`, `campo_voraz.py`, los `resume_*.py` y sus resultados en esta carpeta.
