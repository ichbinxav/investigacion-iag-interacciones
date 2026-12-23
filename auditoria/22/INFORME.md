# Auditoría 22: Interacciones LXVIII, LXIX, LXX e IX_Lanzar

23 de diciembre de 2026. Las rutas son de `CODEX/outputs/Interacciones_LXX` salvo que se diga otra cosa.

## Veredicto

**Las cifras son ciertas, pero son de evidencia y de tokens, no de respuestas.** He recontado con el tokenizador B, E, G, K y L: coinciden exactas (E: 1.463.235 tokens, 60,598 %, 3.168 de 3.205). Las huellas cuadran: 123 de 123 del manifiesto auditado, y los 17 archivos que difieren del original son los 17 declarados. **La campaña de GPU no está lista para lanzarse:** un fallo del lanzador la haría arrancar sin sus paquetes.

El objetivo («más del 60 % y cero aciertos perdidos») no está demostrado. En la única prueba completa con respuestas (Qwen 0,5B en el Mac), E ahorra un **59,1 %** de entrada y pierde aciertos.

## Fallos

**Graves**
1. **El lanzador pierde el entorno de Python.** `IX_Lanzar/launch_control.py:210` usa `Path(sys.executable).resolve()`, que sigue el enlace del entorno virtual hasta el Python del sistema. Comprobado aquí: el Python resultante da `No module named 'numpy'`. Con un entorno virtual, los 21 pilotos fallarían al importar torch. No pasa si el Python no es un enlace.
2. **El juez final mide casi solo el formato.** `IX_Lanzar/final_frontier.py:29-30` usa coincidencia exacta. En las 3.205 respuestas guardadas del Mac:

| E frente a contexto completo | Completo | E | Gana / pierde |
|---|---:|---:|---:|
| Coincidencia exacta | 116 | 123 | 77 / 70 (p = 0,62) |
| Contiene la solución (palabras enteras) | 943 | 1.302 | 497 / 138 (p < 10⁻⁴⁷) |

   Lo avisó ya `AUDITORIA_WEIGHTLAB.md` (38.6) y sigue sin corregir en la copia auditada.

**Medios**

3. **El corte del selector falla más de lo que promete en 2Wiki.** Se calibró dándole los documentos de solución (`LXIX/learn.py:72`), pero se usa con los que elige el filtro. El README cuenta la diferencia, no su efecto:

| Regla, 2Wiki | Fallos esperados | Reales |
|---|---:|---:|
| 5 (E) | 12 | 26 (p = 0,027) |
| 10 (F) | 22 | 45 (p = 0,009) |
| 20 (I) | 42 | 85 (p = 0,0007) |

   En Hotpot no se demuestra. El selector que mira todos los documentos, calibrado como se usa, sí cumple (regla 30: 62 esperados, 59 reales). Apunta a la calibración, aunque también cambia el modelo. Los valores p no están corregidos por mirar varias reglas.

4. **El README llama «una sola política» a lo que es la mejor por pregunta.** `final_frontier.py:31` toma el mínimo en cada pregunta. Con full y E y coincidencia exacta: dice 56,6 %; la respuesta correcta a esa frase es **0 %**.
5. **E no supera a B con seguridad.** +26/−12, p = 0,034 sin corregir; se eligió entre muchas reglas. G y L tampoco superan a E (+5/−8 y +4/−0, p = 0,58 y 0,125).
6. **Los rivales BM25 de frases son flojos.** Con gasto parecido conservan toda la evidencia en 1.326 a 1.374 preguntas, frente a 3.168. Ganarles no prueba ventaja sobre un clasificador entrenado.

**Leve:** 7. `launch_control.py` admite un `--batch` distinto en el piloto y en la campaña sin avisar. Leído, no ejecutado.

## Mejoras

| Qué | Antes | Después | Archivo |
|---|---|---|---|
| Lanzador | Python sin numpy | Conserva el entorno; pasan sus 7 pruebas | `launch_control_corregido.py` |
| Juez final | Solo exacta; una política: 56,6 % | Añade «contiene» y la cifra real de una política: 0 %. El resto sale idéntico al viejo con `--metric em` | `final_frontier_corregido.py` |
| Corte en 2Wiki, 1.000 repartos | Promete 1,5 % y falla 2,26 % | Falla 1,27 %. **Cuesta ahorro:** de 67,0 a 62,3 % | `recalibra.py` |

**Intento que no pasó mi criterio.** Un selector de frases ajustado con el flujo real ([criterio previo](CRITERIO.txt)) logra 3.175, 3.178 y 3.178 preguntas completas con tres semillas, frente a 3.172 de L. No es significativo (p = 0,65, 0,33 y 0,26) y en una semilla el ahorro se queda en 59,93 %. **No cuenta como mejora.**

Queda un indicio, mirado después: con objetivo del 62 % conserva 3.172, 3.166 y 3.169, frente a 3.154 de L. Pero ahorra algo menos (61,9 a 62,1 % frente a 62,3 %), usa más etiquetas de estas preguntas que L, y 563 preguntas comparten algún título de solución con otra. Hay que probarlo en preguntas nuevas.

## Para PHI CORE

- **Sirve la regla:** una promesa de error solo vale si se calibra con la máquina entera funcionando, no con una pieza alimentada con la solución. Aplica al «cuándo me fío» del criterio 3.
- **Sirve** separar siempre lo mejor por pregunta (techo) de lo que hace una política fija.
- **No sirve** el selector en sí: es específico de preguntas en inglés con diez documentos. No es una pieza general.

## Lo que falta

- **No mirado:** los parquet originales no están, así que no he reentrenado ni comprobado solapes entre entrenamiento y examen. Tampoco LLMLingua-2, Provence, la GPU, Slurm ni los tres ZIP originales.
- **Solo leído:** `gate.py`, `ensemble.py`, `rescue.py`, `quantization.py`, `compute_gpu.py`, `profile_gpu.py` y `resource_gate.py`.
- La parte de reintentos de `final_frontier` se probó con confianzas inventadas: las respuestas del Mac no las guardan.
- **Incumplí tres límites de ejecución:** varias órdenes pasaron de 40 segundos, durante unos minutos tuve dos procesos a la vez, y dos cálculos se cortaron y se rehicieron por partes.
- Hacen falta preguntas nuevas: las 3.205 son de desarrollo.

Reproducir: `verifica.py`, `respuestas_mac.py`, `recalibra.py`, `rasgos.py` y luego `selector_cruzado.py` (salidas en `salida_*.txt`).
