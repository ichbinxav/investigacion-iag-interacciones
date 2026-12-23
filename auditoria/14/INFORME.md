# Auditoría 14: Cognition Zero H130 y H140, COGNITION_01 y `cognition_zero/`

23-12-2026. No se ha modificado ningún original.

## Veredicto
**Lo principal se sostiene.** Los teoremas de rondas y de redondeo son correctos y las cifras que he repetido salen iguales. Hay **un número equivocado** en la nota del teorema. Y la conclusión de COGNITION_01 («la memoria no ayuda a un buen rival») vale solo para aquella memoria: con otra forma de guardar y usar lo aprendido, sí ayuda, en tareas hechas de piezas ya vistas.

## Fallos
**Medios**
1. **Coste mal escrito en el teorema.** `Teorema_Interacciones_General.md`, «Primer tamaño donde falla la regla»: dice que con f = 2 el coste correcto es 10 y el atajo daría 9. Esos son los tamaños de la cobertura. Con su propia fórmula, Q₂ = 10 + 2 = **12**, y el atajo daría **11**. El argumento no cambia. La copia incluida en `H140.zip` tiene el mismo error. Se reproduce con `./run.sh seis_coste.py ../../cognition_zero`.
2. **`e8_pythia/LEEME.md` calla que el intercambio empeora fuera del ajuste.** En `wl26_e8_ampliado.json` la perplejidad baja en calibración (211,87 a 209,79), pero en `hold` sube de 140,08 a 141,09. En `long` baja de 31,75 a 31,68 con un acierto menos. El primer ensayo empeora en las dos reservas. Se eligió con 128 predicciones: no hay mejora demostrada.

**Leves**
3. H130: 268 funciones exactas frente a 255 al azar no es una ventaja demostrada (15 mundos ganados, 6 perdidos, 39 empates; prueba de signos, p = 0,078). El informe da los recuentos, pero no lo advierte.
4. `teoremas.py` comprueba 5 canales solo hasta r = 2. En 37 de las 180 clases de familias eso no basta para afirmar «todo r».
5. `cognition_zero/HUELLAS.sha256` no cuadra con `PROCEDENCIA.md`: se amplió a las 5:33 y las huellas son de las 5:15. Las otras 12 cuadran.

## Mejoras medidas
**1. Una memoria que sí ayuda** (`piezas.py`). Guarda solo las soluciones que sus piezas no supieron componer y busca con ellas desde los dos extremos. Criterio y programa congelados antes de abrir las semillas 7000–7019 (60 mundos). Aciertos en transferencia + novedad, en puntos frente a la bidireccional sin memoria:

| Presupuesto | Memoria anterior (mixto) | Memoria de piezas |
|---:|---|---|
| 100 | −2,29 [−4,13; −0,52] | **+15,52** [13,40; 17,64] |
| **200 (principal)** | −9,41 [−11,74; −7,01] | **+19,79** [16,25; 23,26] |
| 500 | −8,51 [−10,80; −6,18] | **+14,76** [12,01; 17,64] |
| 2.000 | +0,80 [0,21; 1,39] | **+2,05** [1,22; 2,92] |

- **Cumple el criterio.** Con 200 supera además a piezas al azar (+28,65 [25,14; 32,08]) y a piezas aprendidas en otro mundo (+28,92 [25,66; 32,15]).
- **Tiene un precio.** Con 200, transferencia pasa de 38,5 % a 75,9 %, pero lo nuevo baja de 61,8 % a 46,4 %.
- **Es el caso más favorable:** esas tareas son, por construcción, dos piezas ya vistas y a veces una operación más. Yo conocía el generador al diseñarla. Requiere operaciones invertibles.
- Los intervalos valen para estos 3 dominios.

**2. Menos intervenciones en H140** (`adaptado.py`, `segundo.c`). H132 dejó abierto si tres eran el mínimo. Con una es imposible en estas 120 redes: «copiar i» siempre empata con un mínimo o un máximo que incluya i.

| 120 redes, todas las reglas exactas | Intervenciones | Lecturas |
|---|---:|---:|
| Al azar (H140) | 875 | 7.408 |
| Activa (H140) | 455 | 5.564 |
| Plan de tres (H140) | 360 | 4.109 |
| Segundo estímulo calculado con la primera respuesta | **250** | **3.851** |

- 110 redes salen con dos, que es su mínimo; 10 necesitaron una tercera.
- En 60 redes nuevas (semillas 30000–30059): 54 con dos y 6 con tres, 126 intervenciones.
- Cuesta más cálculo: hasta 1,4 millones de pasos de búsqueda por red. En las 120 redes repetí la búsqueda varias veces; en las 60 nuevas, una sola pasada.
- No sé si dos bastan siempre. Tampoco encontré un par fijo que sirva para toda la gramática.

**3. Redondeo comprobado para todo r** (`redondeo_todo_r.py`). Otra comprobación, sin los certificados de H118: las 7.020 familias de hasta 5 canales cumplen C_r = ⌈rρ⌉ para cualquier r. Basta llegar al orden q en que la cobertura es exacta (q ≤ 5) y encadenar. Cotas en aritmética exacta. Antes: 5 canales hasta r = 2.

**4. Texto corregido:** `Teorema_Interacciones_General_corregido.md` (solo cambia esa frase). Para `LEEME.md` propongo añadir: «En `hold` la perplejidad empeora un 0,7 %; no hay mejora demostrada».

## Para PHI CORE
- **Ayuda (H140):** elegir el siguiente experimento calculándolo a partir de lo que sigue siendo posible, en vez de escogerlo entre candidatos al azar. `nucleo.py`, `_prueba`, hoy compara 12 entradas al azar.
- **Ayuda (COGNITION_01):** guardar solo lo que no se sabía componer. `lenguajes/programas.py`, `recuerda`, guarda todos los trozos de cada programa, que se parece a la memoria que aquí perdía. Es una hipótesis: no la he medido en PHI CORE.
- **Ayuda (H130):** parar solo cuando todas las leyes vivas dan la misma respuesta.
- **No ayuda:** el intercambio E8, las preguntas sobre efectos de H130 (268 frente a 270 sin ellas) y la prueba de causalidad, que es conocida.
- **Límite común:** en todos estos ensayos el lenguaje de leyes lo puso una persona. Nada de esto muestra invención de piezas nuevas ni es una IAG.

## Qué he ejecutado y qué no
- **Ejecutado:** huellas de los ZIP H130 y H140; de H140, `audit.py`, `transfer.py` y `temporal/run.py`, con huellas idénticas; `rival.py` con presupuesto 2.000; `teoremas.py` en 7 de sus comprobaciones (la de 5 canales no acabó en 38 segundos; la sustituye la mejora 3).
- **Solo leído:** la demostración de Q_f = C_{f+1} + f (no le encuentro fallo), la de las 375 lecturas y el código de E8, que necesita modelos que no están.
- **Sin mirar:** los programas de H130 (solo huellas y tablas), `run.py`, `followup.py` y `field/` de H140, los chats, el Traspaso Maestro y H65–H120.
- La máquina iba muy cargada: no doy tiempos. El disco se llenó durante la primera pasada con 100 y 500; repetí el mismo programa congelado.

Repetir: `./run.sh piezas.py ../../cognition_zero/cognition_01/original ../../cognition_zero/cognition_01/memoria.py 200 7000 20 salida.json`. `adaptado.py CARPETA_H140 comprueba 14100 120 segundos_120.txt` (y `30000 60 segundos_nuevas.txt`).
