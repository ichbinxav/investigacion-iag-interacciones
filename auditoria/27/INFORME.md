# Auditoría 27: tres_ideas y teorema general de Interacciones

23-12-2026. No he tocado ningún original.

## Veredicto
**El teorema es correcto; su ejemplo numérico, no.** Con dos triángulos y f = 2 el coste es 12, no 10. En `tres_ideas`, las cotas y las cifras del 7B guardadas se sostienen, pero el "77 frente a 30" compara con un rival flojo y a los tamaños del piloto les faltan entre 2,1 y 2,8 MB.

## Fallos

**Medios**
1. **Ejemplo del teorema mal calculado** (`cognition_zero/Teorema_Interacciones_General.md`, línea 119, y `COGNITION_ZERO_Traspaso_Maestro.md`, línea 1209). Dice "con f = 2 el coste es 10 y el atajo 9". Esos números son C₃, sin sumar los f fallos. Lo correcto es 12 y 11. `seis_canales.py` lo comprueba sin usar la fórmula: ninguna estrategia baja de 12 y la cancelación nunca pasa de 12.
2. **"77 de 80 frente a 30"** (`AUDITORIA_WEIGHTLAB.md`, sección 62; `tres_ideas/sintetico.py`, líneas 8-11). La individual propone un solo reparto. La convexa se queda con el mejor de todos los que visita: 36 de 495 de mediana. Su redondeo solo acierta 51. Al dejar que la individual mejore por intercambios, acierta 74.
3. **Faltan bytes** (`tres_ideas/rapida.py`, línea 39). El cuantizador guarda un cero por bloque (`logits.py`, línea 19) y la cuenta solo incluye las escalas. Con ellos, 308 MB son 310,3 y 366 MB son 369,0. WL27 no usa ceros, así que "a los mismos bytes" no es exacto.

**Leves**
4. La mejora conjunta de "hasta −3 %" es −3,5 % [−11,0; +0,2] y depende de una ventana: sin ella queda en −0,7 %. A 290 MB sí se sostiene: −1,5 % [−2,6; −0,7].
5. La nota deja abierta la prioridad, pero `agentes/antecedentes_teoremas` ya encontró que el redondeo hasta 5 canales no es nuevo y que la fórmula Q_f solo podría serlo en parte.
6. "Entre 23 y 25" lecturas para 256 posiciones y 4 fallos: el 23 sale de `bf_EI.py`; el 25 no lo respalda ningún programa de la carpeta. Busqué el código que falta (257 palabras) y me quedé en 256, que solo cubre 255 posiciones. No refuta el 25.

## Mejoras medidas

| Qué | Antes | Después |
|---|---|---|
| Ejemplo del teorema, f = 2 | 10 frente a 9 | 12 frente a 11, comprobado por enumeración |
| Rival en los 80 problemas publicados | individual: 30 aciertos | individual + intercambios: 74 (convexa: 77) |
| Lo mismo, 200 problemas nuevos de 12 filas | 100 | 194 (convexa: 198) |
| Lo mismo, 60 problemas nuevos de 20 filas | 13 | 58 (convexa: 57) |
| Tamaño del piloto con 15.000 filas | 307,9 MB | 310,3 MB |

**Lectura:** casi toda la ventaja viene de evaluar el error exacto, no de la convexidad. Lo propio de la versión convexa es la cota, que dice cuánto queda por ganar.

`Teorema_Interacciones_General_corregido.md` corrige el ejemplo, los antecedentes y los límites (averías persistentes, f como tope conocido).

## Para la IAG (PHI CORE)
- **Sirve** la cancelación cuando hay un tope conocido de lecturas falsas y se puede repetir la pregunta.
- **No sirve como regla general de ruido.** Si cada lectura falla al azar, conviene parar por ventaja entre respuestas y no por f+1 iguales. Cálculo exacto (`votos_azar.py`): con un 20 % de fallos y error máximo del 0,1 %, 8,3 lecturas frente a 13,8 (−40 %). Con pocos fallos y poca exigencia se invierte: hasta un 13 % más. No está probado dentro de PHI CORE.
- **Sirve** la idea de dar una solución junto con una cota de lo que falta.
- **No aportan** a la IAG el reparto de filas a 8 bits ni la tabla de códigos.

## Comprobado y bien
- Releí las pruebas de las dos cotas, la lista fija, la reposición aplazada y el certificado: sin huecos.
- El verificador del autor acepta 7.020 familias, 10.767 planes y 993 con repetición. `teoremas.py` pasa en los cinco modos cortos que ejecuté.
- KL de la tabla del 7B y −37 % [−56; −13] frente a Q5_K: se repiten. Esa comparación ya estaba retirada porque Q5_K no estaba calibrado.

## Lo que falta
- `tres_ideas/logits.npz` no existe. No pude recalcular el error a 4 bits (0,124), las cotas del 9-17 % ni el efecto de los bytes en el error.
- `refute_abcd.py`, `bf_EI.py` y `conjunta.py`: leídos, no ejecutados. De los dos primeros usé las salidas guardadas en `agentes/reproducibilidad/salidas`.
- Interacciones LXIII (24 reintentos, 1.456 de 1.600), también en la sección 62: no mirado.
- Bibliografía: sin red; uso la búsqueda del otro agente.
- Averías persistentes con f ≥ 2: el coste exacto sigue abierto.

## Repetir
Desde esta carpeta, con `python -I`: `seis_canales.py`; `sintetico_rivales.py 12 4 80 5 3000` (nuevos: `12 4 200 2701 1000` y `20 6 60 2702 600`); `reales_7b.py ../../tres_ideas`; `votos_azar.py`. Las salidas están en los `.txt`.
