# ¿Se pueden repetir las pruebas?

> **Corregido tras la revisión (23-12-2026).** Manda este recuadro si contradice al texto.
> - Se repiten todos los análisis que tenían salida publicada. Un programa (`curva.py`) falla sin retoque y 18 salidas no tenían nada publicado con que compararse.
> - Del 71 de 71: en la primera pasada fallaron 8, y 4 se resolvieron adoptando la regla publicada.

**Sí, los análisis. Todos los que tenían una salida guardada con que comparar han vuelto a dar exactamente lo mismo, byte a byte. No he comprobado los modelos: que el modelo vuelva a producir las mismas pérdidas sigue sin verificarse.**

El índice de las 15 fichas (pregunta, resultado, órdenes, datos, qué hay en disco y qué falta) está en [INDICE.md](INDICE.md).

## Qué he medido

| Comprobación | Resultado |
|---|---|
| Archivos publicados comparados con su repetición | 38 de 38 idénticos byte a byte (29 programas) |
| Salidas que nadie guardó, contra las cifras de los informes | 43 de 43 cifras cuadran |
| Cuentas propias desde los datos brutos, con otra semilla | 71 de 71 cuadran, tras corregir tres lecturas mías (ver abajo) |
| Huellas SHA-256 de las listas vigentes | 369 de 369 correctas (23 listas) |
| Control: cifras estropeadas a propósito | 699 de 699 detectadas, tras corregir el comparador |

Todo se ejecutó en CPU. Las repeticiones de programas ajenos (`repite.py`) corrieron además sin red y sin permiso para escribir fuera de esta carpeta. La segunda pasada completa se hizo además con la carpeta temporal bloqueada, usando solo las copias de `rescate/`.

## Lo desfavorable

- **Un programa publicado falla.** `campana_4bits/work/curva.py` se para con `KeyError: 4.35`: después se añadió una prueba a 4,35 bits que el programa no conoce. Sin esa prueba funciona y da las cifras publicadas (+276,7 %).
- **Había datos solo en una carpeta temporal que se borra al reiniciar.** Sin ellos no se podían repetir los votos, el códec contra el estándar, el vocabulario ni parte de otras dos pruebas. He guardado copia de lo pequeño en `rescate/`.
- **105 de los 238 programas llevan escrita la ruta de esa carpeta.** Tras un reinicio no arrancan sin cambiarla. `repite.py` lo hace para los análisis, no para los que usan el modelo.
- **Faltan dos piezas en las carpetas publicadas:** `vectores_05B/captura.py` (copiada en `rescate/`) y `tres_ideas/logits.npz` (perdida; rehacerla exige leer el modelo de 7B por internet).
- **WL27, WL28, EXL3 y tres ideas no se pueden medir otra vez sin internet.** El modelo de 7B y los dos EXL3 no están en disco.
- **Los textos de Wikipedia no se pueden volver a recoger iguales:** el programa pide «los más recientes». Sirven los que están guardados, ya convertidos en fichas.
- **El paso de CSV a `votos.npz` no tenía programa.** Lo he rehecho y sale idéntico.
- **Muchos análisis no guardaron su salida.** Es el caso de rondas, la primera fase de vectores, las tres ideas y ocho programas de políticas.

## Mis errores y cambios

- **Primera pasada independiente:** fallaron 8 comparaciones por tres lecturas mías equivocadas: usé la columna con temperatura ajustada en la prueba de 4 bits (1), no apliqué la regla de intervalos del códec contra el estándar (4) y tomé la selección conjunta en lugar de la individual en tres ideas (3). Se conserva en `salidas/independiente_primera_pasada.txt`.
- **Intervalos del códec contra el estándar:** la publicación usa el más ancho de cuatro métodos. Un remuestreo simple da intervalos más estrechos con la misma cifra central. Tuve que leer su regla para igualarla, así que ahí la comprobación es menos independiente.
- **Comparador:** al principio no vio 2 de 699 alteraciones, en valores p del orden de 10⁻¹⁰. Quité la tolerancia que las ocultaba.
- **Un programa largo:** `refute_abcd.py` no cabía en dos minutos. Lo ejecuté en 13 tramos y todos acabaron. No hay salida publicada con que compararlo.
- **Un archivo temporal mío** estuvo un instante en `/tmp` y lo borré. No he cambiado nada de las demás carpetas.

## Detalles que conviene saber

- **Huellas antiguas:** 35 entradas de listas históricas no casan (versiones retiradas de rondas, compensación y WL28). Es lo esperable: describen versiones anteriores.
- **Políticas de contexto:** los aciertos publicados en los archivos son 92, 147 y 145 (completo, I y C); el texto de la auditoría da 91, 144 y 141 con otra forma de normalizar. Con mi propia normalización salen 93, 148 y 146. La I sigue siendo la mejor en los tres casos.
- **Velocidad de WL27:** la tabla dice «mediana de tres rondas», pero junta todos los pasos en una sola mediana. Con la mediana de las tres medianas salen 184, 190 y 170 ms, no 199, 192 y 176. La conclusión, sin diferencia clara, es la misma.
- **EXL3:** el veredicto repetido es el publicado, «no ganamos». El intervalo a 4 bits sale [0,986; 1,029], como en su archivo; la auditoría (71) escribe [0,987; 1,028]. No cambia nada.

## Qué clase de prueba es cada cosa

- **Demostrado:** nada nuevo.
- **Medido aquí:** que los análisis se repiten y que las huellas vigentes casan.
- **Simulado:** el ahorro de encargos con votos reales, y los 80 problemas de las tres ideas.
- **Supuesto:** que los datos guardados son lo que produjo el modelo. Las huellas prueban que no han cambiado desde que se anotaron, no cómo se obtuvieron.

No he repetido los programas que necesitan modelo, GPU o red, ni los que dejaron los revisores en las carpetas `revision/`.

## Cómo repetirlo

Desde la carpeta raíz, con `OMP_NUM_THREADS=2`:

```
python -I agentes/reproducibilidad/repite.py --rescate        # todo; o el nombre de una prueba
python -I agentes/reproducibilidad/independiente.py           # necesita también el CSV público de CIFAR-10H (43 MB, solo en la carpeta temporal)
python -I agentes/reproducibilidad/huellas.py
python -B agentes/reproducibilidad/control_negativo.py
```

El criterio, escrito antes de repetir nada, está en [CRITERIO.md](CRITERIO.md).
