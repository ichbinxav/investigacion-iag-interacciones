# Auditoría 20: Interacciones, parte 03 (LXIII)

**Dónde está:** el ZIP no está suelto. Va dentro de `Descargas/OneDrive_1_22-12-2026.zip` y solo trae LXIII, con copias de LX, LXI y LXII. Lo he leído en memoria.

## Veredicto
Las cuentas son correctas y el informe original no oculta sus derrotas. Pero el ensayo de palabras compara mal los prompts: **enseña unos signos y puntúa otros**. Sus 1.408 aciertos frente a 912 no miden cuánto vale acortar el prompt. En documentos, la ventaja de «parejas» en cobertura desaparece al juntar todos los datos.

## Comprobado (ejecutado)
- Huella del ZIP, CRC de los cinco ZIP y las 7 huellas de protocolo, datos y salidas: correctas. Las 19 de `temporary_hf_cache.sha256` son de archivos que no vienen.
- `score63.py`, `cascade_frontier.py`, `cache_router.py` y `audit.py`: mismas cifras. Solo cambia el último decimal de una suma de segundos.
- Las 5.076 preguntas de LXII: 2.567.574 tokens y 5.052 evidencias completas, desde los CSV.

## Fallos

### Graves
1. **Se puntúan signos distintos de los enseñados.** En `plan.json`, tras cada ejemplo va el token 16930 («+» con salto de línea) o el 6913 («-» con salto de línea). `wl12/run63.py` lee solo el 10 y el 12, los signos sueltos. LXV lo confirma: con salida libre, el modelo nunca elige esos dos en las 1.600 palabras.
   - Usar los tokens correctos no basta para arreglar el prompt largo: según LXV, sumando 14 variantes queda en 861. Lo que falla es leer la respuesta así. También según LXV, un clasificador lineal sobre el mismo estado interno da 1.504 con el largo y 1.498 con el corto: **la ventaja del corto desaparece**. Estas cifras de LXV las he leído, no repetido.
2. **La meta «cero pérdidas» se mide contra una referencia rota.** El largo dice «negativo» en 1.455 de 1.600. Ya constaba en el proyecto; lo confirmo.

### Medios
3. **El umbral de la cascada no es estable.** Sale del máximo de 3 casos. En 300 repartos, solo 65 acaban sin pérdidas; el 5 % peor pierde 16 o más. Las 9 observadas son normales (probabilidad 0,13 de 9 o más).
4. **«Parejas domina» vale para un tramo.** Allí gana 7/0 a la mezcla recalibrada (p = 0,016). En los cuatro tramos juntos es 11/9 (p = 0,82).
5. **No se puede repetir desde el paquete.** `tokenizer.json` es el de T5, no el de Qwen. Faltan el de Qwen, los pesos y el parquet de 2Wiki.

### Leves
6. La puerta de caché cuenta el coste del selector al decidir, cuando ya está pagado.
7. La cascada conservadora gasta un 18,7 % más que usar siempre el largo y no protege nada que el largo no proteja ya.
8. La ponderación por coste eligió el valor extremo de su rejilla (1,0): no se sabe si el óptimo está más allá.

## Mejoras medidas

| Qué | Antes | Después |
|---|---|---|
| Corte ajustado en 400 palabras, corto | 1.408 | 1.456 (ya conocido) |
| Lo mismo **sin etiquetas**: corte en la mediana | 1.408 | **1.455** |
| Sin ejemplos, corte en la mediana | 1.082 | **1.265** |
| Largo, corte en la mediana | 912 | 1.182 |
| Parejas contra mezcla | 7/0 en 2.000 | **11/9 en 7.076**, con 1,46 % menos tokens [1,07 a 1,86] |
| Puerta de caché, original al 50 % | 0,142465 $ | 0,142428 $ (**irrelevante**) |

- La mediana aguanta en 300 repartos: 1.454,8 de media con el corto [1.441 a 1.467]. **Tiene truco:** funciona porque hay mitad de positivas y mitad de negativas. Con otra proporción fallaría.
- Todo esto es posterior: las 1.600 palabras ya estaban vistas.
- **Intento fallido:** una escalera sin ejemplos → corto da los mismos 1.456 y ahorra 46,8 %. El corto solo ahorra 61,5 %. No sirve.

Programas: `lxiii_corregido.py` y `parejas_reunidas.py`, con sus salidas.

## Para PHI CORE
**Ayuda:**
- Comprobar que lo que se puntúa es lo que se enseñó, antes de comparar nada.
- Separar «no lo sabe» de «lo sabe y se lee mal»: mirar el orden (área ROC) además del acierto.
- No tomar como verdad a una referencia sin compararla con la respuesta constante.
- No dar por seguro un umbral sacado de un máximo con pocos fallos.

**No ayuda:** el selector de documentos, la puerta de caché y la cascada. Ahorran texto; no aprenden leyes de un universo.

## Qué falta
- Repetir el ensayo puntuando 16930 y 6913 (hacen falta los pesos o los estados guardados en LXV, que no están aquí).
- No mirado: el motor `wl12` por dentro (solo `run63.py`, `reader12.py` y sus registros), `WeightLab_20.zip`, los programas de LX y LXI, y las demostraciones de `Teoria.md` y `theory.md`. `budget_audit.py` está leído, no ejecutado. De PHI CORE solo he leído el principio de `CONTRATO.md`.
