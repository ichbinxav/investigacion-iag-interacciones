# Auditoría 29: `wl27_prueba` y `codec_contra_estandar`

## Veredicto
- **WL27:** la prueba está bien hecha y sus cifras de calidad salen iguales al rehacerlas. Pero WL27 ya no compite: en los textos nuevos de WL28 pierde contra un Q4_K calibrado que ocupa **60 MB menos**.
- **Códec:** gana a 2 y 3 bits. El ahorro publicado a 4 y 5 bits (0,20 y 0,12 bits por peso) **sale de la forma de interpolar**; con una interpolación que acierta mejor es 0,00 y −0,05.

## Comprobado (ejecutado)
- Las 6 huellas de `CONGELADO.sha256` cuadran, y la del binario de WL27 también.
- Todos los cambios de perplejidad y aciertos de WL27 salen iguales. No hay textos repetidos. Juntando los parecidos (en español, 100 textos son 88 grupos), los intervalos apenas cambian.
- Con el archivo real y un programa mío, las 240 predicciones de validación salen iguales (diferencia máxima 0,00001).
- Códec: los 23 contrastes son coherentes con las medias, desviaciones y perplejidades guardadas.

## Fallos

### Graves
1. **Ahorro del códec a 4 y 5 bits.** `analiza.py` (`equivale`) une con una recta puntos de una curva muy doblada. Quitando un punto conocido y prediciéndolo con sus vecinos, la recta exagera el daño 2,3 veces (error típico); con el logaritmo del daño, el error es de 1,15 veces. Afecta a `INFORME.md` §3, §4, §8 y §9 y a `AUDITORIA_WEIGHTLAB.md` líneas 2780 y 2803-2805. El «hay producto» a 3 bits se mantiene: 0,35, por encima del 0,25 exigido.

### Medios
2. **Faltaba un rival calibrado para WL27.** Q5_K y los 4 bits de su examen no lo eran o eran propios. Medido abajo.
3. **El error de pesos ordena, pero no mide.** El informe destaca una correlación de 0,996, que viene de mezclar de 2 a 6 bits. A error parecido, el códec daña más: daño dividido por error al cuadrado, 7,2 y 5,9 (códec a 4 y 5 bits) frente a 4,1 y 3,6 (Q4_K y Q5_K).
4. **El experimento del códec no se puede repetir.** La carpeta `decisivo` que cita ya no existe. Faltan el banco, `cuant.py` y las pérdidas por ventana, que el informe da por conservadas. Solo quedan resúmenes.

### Leves
5. **Memoria:** los 738 MB ahorrados superan el máximo posible, 724. Lo medido coincide con bloques de 16 MiB del gestor de memoria. Lo que cambia de verdad son **723 MB**. El criterio de 600 se cumple igual.
6. La sección 61 dice que el análisis se fijó con su hash. `analisis.py` **no está** en `CONGELADO.sha256`: se guardó 10 segundos después, con la evaluación ya lanzada y 72 minutos antes de los resultados. `servir.py` tampoco está.
7. Corrigiendo por seis idiomas, la ventaja de WL27 sobre 4 bits en hindi deja de estar demostrada [−0,38; +0,04]. Las derrotas ante Q5_K en español, coreano, árabe e hindi se mantienen.
8. Códec: H2 cumple su criterio escrito («confirmada») y el informe la llama «parcial». Falta el resultado de H3 con las dos correcciones prometidas. En §6, «salvo los dos últimos» incluye por error un efecto del 86 %.

## Mejoras medidas

| Qué | Antes | Después |
|---|---|---|
| Ahorro del códec, 5 / 4 / 3 / 2 bits | 0,12 / 0,20 / 0,39 / 0,50 | **−0,05 / 0,00 / 0,35 / 0,50** |
| WL27 frente a Q4_K calibrado (307 MB), seis idiomas | sin medir | **+0,60 % [0,30; 0,89]**, peor WL27 |
| WL27 frente a WL28 `mix_337` (337 MB) | sin medir | **+0,81 % [0,55; 1,07]**, peor WL27 |
| WL27 frente a Q5_K calibrado (375 MB) | sin medir | **+0,69 % [0,43; 0,95]**, peor WL27 |
| Daño de WL27 sumando **un número** (+0,244) a las filas de 4 bits | +0,77 % | **+0,50 %** (cambio −0,27 [−0,38; −0,16]) |

Las comparaciones de WL27 usan 21.760 predicciones de 340 textos, 240 de ellos en los seis idiomas. El criterio se escribió antes de medir. En inglés solo, ninguna de esas tres diferencias está demostrada. Los rivales se calibraron en seis idiomas y WL27 solo en inglés: es una comparación de productos, no de formatos.

**Sobre el número único.** En WL27, las palabras con fila de 8 bits ganan probabilidad y las de 4 bits la pierden, en los seis idiomas. El número se ajustó con los textos del examen de WL27 y se midió en los de WL28.
- **Control:** `mix_337`, casi igual al original, también mejora con su propio número (−0,13 %). Así que cerca de un tercio de la ganancia es adaptación al texto y no reparación. WL27 gana 0,24 puntos más [0,14; 0,34].
- Fuera de los seis idiomas no está demostrado: −0,16 % [−0,34; +0,03].
- No salva a WL27: corregido, sigue peor que Q4_K calibrado (+0,33 % [0,04; 0,63]).

## Para PHI CORE
**Ayuda:**
- Elegir la escala de una curva prediciendo un punto que ya se conoce. Aquí separa un ahorro real de uno falso.
- Tras comprimir o reparar solo una parte, comprobar si esa parte queda desplazada frente al resto. A veces basta un número.
- Medir por el efecto en la predicción, no por el parecido de las piezas.
- Poner el mismo arreglo a un control casi sano antes de decir que «repara».

**No ayuda:** el códec, los formatos y los MB. Abaratan un modelo, no le enseñan nada.

## Falta
- Repetir el códec guardando las pérdidas por ventana, con Q4_K y Q5_K calibrados y un modelo de salida separada.
- El número único frente a la salida FP16 original: usé `mix_337` porque la original exige red.
- No repetí la evaluación del 7B completo, ni la memoria, ni la velocidad, ni la cuantización del códec. No verifiqué los Q contra llama.cpp.
- Dos tandas mías se solaparon un momento, contra la regla de un proceso. El resultado coincide con la primera medición (diferencia máxima 0,00002).

## Repetir
Los programas llevan su uso en la primera línea: `ahorro_en_bits.py`, `recuenta_wl27.py`, `wl27_en_examen28.py` y `compara28.py`, `wl27_por_tipo_de_fila.py` y `corrige_desfase.py`, `control_mix337.py` y `lee_control.py`. Criterios en `CRITERIO.txt`; resultados en `salida_*.txt`. Los parciales están en una carpeta temporal y se rehacen en unos 10 minutos.
