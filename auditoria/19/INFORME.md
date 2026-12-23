# Auditoría 19 · Interacciones, parte 02

Contenido: V, VI, VII, VIII, IX, XXI (solo la Comparativa), LVI (con LIV dentro), LVII, LX, LXI y LXII. Los 12 archivos cuadran con `SHA256SUMS`.

## Veredicto

Las cifras que he recalculado salen de los datos guardados y las garantías que he revisado se sostienen. No he encontrado ningún fallo grave. Los puntos flojos son los rivales de IX y XXI. La mejora principal está en la certificación de LX: usaba una cota de redondeo más floja que la que demuestra su propio anexo. Corregida, el tope de lecturas baja de 100 a 93, con la etapa de 100 solo como respaldo.

## Fallos

**Graves:** ninguno.

**Medios**
1. **LX, `cap.py`.** Acota el redondeo de las b entradas añadidas con `20b/g` (cada una por su lado), aunque `Base_redondeo.md`, en el mismo paquete, demuestra una cota conjunta menor. La garantía es válida, pero pide lecturas de más: por eso 10 cambios se iban a 100.
2. **XXI, rival con peor arranque.** `adaptive_cost_4` empieza con 4 lecturas y tiene 16 pasos; sus rivales, con 8 y 12, y otra regla de parada (`benchmark.py`). Con condiciones iguales, la regla nueva no gana: 16,09 lecturas, frente a 15,37 de elegir la máxima varianza y 15,81 de la varianza integrada. Intervalos pareados al 95 %: de −0,30 a +2,05 y de −0,83 a +1,58. El 6,2 % de ventaja publicado viene del arranque y la parada, no del criterio de elección. Adaptarse sí sirve: al azar son 26,48.
3. **IX, falta el rival más simple.** Con umbral fijo basta guardar un número por bloque, cuántos positivos hay. Para 15 minutos y 8 kW se revelan 332 valores, frente a 4.971 del certificado con dos sumas y 1.784 con el máximo. El certificado de dos sumas solo compensa si el umbral se elige después de resumir.

**Leves**
4. **VIII, el muestreo no hacía falta en este tamaño.** Los 1.234.242 casos solo tienen 1.887 contextos visibles distintos. Con 332.112 consultas (la muestra usó 38.896) sale la respuesta exacta. La mejor pareja a ocultar es la de los minutos 19 y 22 (percentil 99 de 259,66 W), no la 19 y 21 (282,09 W). La conclusión de que se pueden ocultar dos y no tres se mantiene: la mejor terna da 360,51 W.
5. **LXII, el híbrido no aporta frente a las parejas solas.** Gana 5 casos y pierde 1 (p = 0,22) con un 3,1 % más de tokens. Frente al individual con el mismo presupuesto, 3 a 0 (p = 0,25). El informe original ya lo insinúa.
6. **LXII, la mejora de respuestas (33 a 46 de 150) está toda en las entradas de más de 512 tokens**, el límite nominal del generador: 28 a 41 en 143 casos; en los 7 cortos, 5 a 5. Es compatible con que el recorte ayude a un modelo desbordado; no demuestra que mejore a uno que no lo esté.

## Mejoras medidas

**Cota de LX con redondeo conjunto** (`cota_conjunta.py`, fracciones exactas). Solo cambia el radio de redondeo; el resto de la prueba es el original. Por qué vale: si con r−1 subidas el defecto pasa de la cota B y con r el exceso también, multiplicando por r y por n+1−r y sumando se contradice la definición de B. Contrastada por fuerza bruta en 9.825 casos positivos y 600 con signos mezclados, sin violaciones.

| Medida | Antes | Después |
|---|---:|---:|
| Cota con 78 lecturas y hasta 10 cambios | 0,00411 | 0,000137 |
| Primer número de lecturas con cota ≤ 0,00036, hasta 10 cambios | 81 | 78 |
| Lo mismo, hasta 15 cambios | 97 | 93 |
| Las 600 ejecuciones de LXI, lecturas medias | 85,33 | 81,56 |
| Las 600 de LXI, máximo de lecturas | 100 | 93 |
| Abstenciones y errores en esas 600 | 0 y 0 | 0 y 0 |
| Riesgo total acotado | 0,000678 | 0,000722 |

Ruta nueva: 56 lecturas (hasta 1 cambio), 78 (hasta 10), 93 (hasta 15) y 100 como respaldo. El riesgo sube un poco, pero sigue bajo 0,001. Con 92 y sin respaldo el riesgo es menor (0,00047), pero hubo 1 abstención en las 600; en otras 205 ejecuciones con semillas nuevas, ninguna.

Límites: simulación, con las hipótesis de LX (hasta 15 cambios de tamaño 80 a 120 en 256 posiciones, error ≤ 1, cuatro lecturas falsas como mucho). Elegí 93 tras ver la abstención con 92 en esas mismas 600, así que la ruta final no tiene ensayo con semillas nuevas. La minimalidad de LIX apenas mejora: con 77 sigue en 0,0032. La demostración necesita revisión externa.

## Lo que está bien

- V: su `auditar.py` pasa entero.
- VI: 400 casos nuevos contra enumeración, sin discrepancias.
- VII: 60 cadenas con código propio, sin discrepancias.
- IX: el verificador recupera 4.971 valores y 367 picos.
- LVI: 10.800 filas, 0 errores; la parada secuencial ahorra unas 8 lecturas en sintético y ninguna en dígitos, como dice.
- LVII: 0 soportes erróneos en los cuatro CSV. La cota de 111 la he leído, no recalculado.
- LX, LXI y LXII: coinciden los totales que he recontado.

## Para la IAG (PHI CORE)

Ayuda:
- Separar proponer de comprobar: un buscador cualquiera propone y una comprobación barata, con riesgo fijado antes, acepta o se abstiene.
- Escalar el gasto según lo difícil que resulte el caso, con el riesgo repartido entre etapas.
- Antes de muestrear, contar cuántos contextos distintos hay: a veces se puede enumerar todo (VIII).

No ayuda:
- Llevar los números 78 o 93 a textos o programas: dependen de sumas con máscaras al azar.
- El redondeo conjunto en activaciones: en LXI empeora la perplejidad de 60,19 a 79,14 (leído, no repetido).
- Presentar "conserva los títulos" como "responde bien".

## No mirado

- `WeightLab_20.zip` dentro de LX, y la cabeza y el modelo Qwen de LX y LXI.
- Reentrenar los selectores de LXI y LXII: faltan los bancos de preguntas y no se usa red.
- Covertype y Hillstrom de IX, que no están en el paquete.
- LIV por dentro, los PDF, los tiempos, las patentes y las citas.
- En LXII, el código de `hotpot`, el SDK y la calculadora solo por encima.
- No sé si `phi_core` ya tiene algo equivalente: solo he visto la lista de archivos.

## Reproducir

`mide_cota.py`, `mide_escalera.py signos|lix|K 10`, `mide_total.py`, `repite_lxi.py`, `mide_ruta.py`, `mide_ruta2.py`, `rivales_xxi.py`, `ix_y_viii.py`. Los que piden carpeta usan el contenido extraído del ZIP. Durante el trabajo el disco llegó a llenarse; solo borré copias temporales mías.
