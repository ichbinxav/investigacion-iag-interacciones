# Auditoría 18 · Interacciones_Auditoria_Parte_01.zip

Contiene los originales de I (`Interacciones_reproducibles.zip`), II, III y IV, los restos de LXVII y copias de texto de otras versiones. He auditado I–IV y LXVII. De las demás versiones solo están los informes, sin código, y no los he auditado.

## Veredicto
Las cifras de I–IV que he recalculado salen. Lo flojo son los rivales: faltaban controles sencillos, y con ellos dos ventajas prácticas (dígitos de II, bosque de IV) se quedan en poco o nada. Lo más sólido es matemático: el certificado de III y el límite de II, que aquí queda demostrado en un rango mayor.

## Qué he ejecutado
- Huellas: 146 de 146 del ZIP exterior y 109 de 109 de II. En III y IV cuadra todo lo extraído (no extraje fuentes, PDF ni HTML). `protocol.md` de LXVII coincide con su sha256.
- I: `verificar.py` pasa.
- II: pérdidas de Qwen recompuestas desde los 19 fragmentos (diferencia máxima 4e-15): PPL 92,10 conjunta, 93,63 individual, 80,17 TC4. El límite c = a/(t+a) sale igual con un programa lineal propio.
- III: `check_certificate.py`, `comparar.py` y `verificar_mixto.py` pasan; los cinco archivos comparados son idénticos. 0 / 99 / 2.377 soluciones con 40 / 41 / 42 píxeles.
- IV: `auditar.py` y `olor.py` pasan. Mi reimplementación da las mismas lecturas: 37,86 y 36,16.

## Fallos
**Medios**
1. **IV: el ahorro de lecturas no tenía el rival obvio.** Reentrenar el bosque leyendo siempre los mismos 36 píxeles da 346,4/360 de media (5 semillas); el bosque de 64 píxeles reentrenado igual da 345,6. El 351 archivado es una semilla alta (las cinco: 352, 344, 344, 345, 343). Lo que sí conserva la parada certificada es la respuesta de un modelo ya dado; eso no lo da el rival. (`rival_bosque_pequeno.py`)
2. **II, dígitos: faltaba el rival de 3 bits uniformes.** La mezcla 2/4 gasta 3 bits de media más la máscara. Tres bits uniformes, sin calibrar: 10.768 bytes frente a 11.034, el mismo acierto (96,94 %) y entropía 0,1082 frente a 0,1098. La mezcla conjunta solo gana en error de salida (0,546 frente a 0,835, 8 de 8 redes). (`rival_tres_bits.py`)
3. **LXVII: el piloto no apoya la política B.** La guía cita B 3/3 frente a 2/3 del contexto completo y omite que las otras tres reducciones, BM25 incluida, también hacen 3/3 (`pilot.csv`; 420 tokens BM25, 359 B). Son tres preguntas.
4. **LXVII: B (60,22 %, 3.154 de 3.205) es la mejor de las 729 reglas de `joint.csv` por encima del 60 %, medida en las mismas preguntas.** La validación cruzada del propio paquete da un punto casi igual (60,07 %, 3.154; `crossfit.log`), así que la cifra aguanta en ese banco. Pierde 39 evidencias más que la regla base (3.193 con 53,35 %). No es reproducible desde aquí: faltan `bridge.csv.gz`, `bounds.csv`, `crossover.py`, `sentence.py` y los datos.

**Leves**
5. **I: «55 de 56 cuartetos incompatibles» no informa de parejas concretas.** Con el coseno medio (−0,384) en todas las parejas salen 56 de 56; barajando cosenos, 54,3 de media. Es consecuencia de que la media sea menor que −1/3. El informe explica ese mecanismo, pero no hace el control. (`controles_olor.py`)
6. **I: la «mejor» recta no se distingue de las otras reglas ajustadas.** Remuestreando ingredientes, la diferencia de RMSE con el ángulo común es −0,016 [−0,047; +0,014]. Sí gana al máximo: −0,137 [−0,202; −0,054].
7. **II, Qwen: la bajada de perplejidad del 1,63 % no es concluyente** ([−4,1; +0,9], Wilcoxon p = 0,20). El informe ya lo dice. Sigue 14,9 % peor que TC4.
8. **IV: en CPU la mejor regla de lectura es 2,8 veces más lenta que leerlo todo** (39,7 frente a 14,1 µs). Está declarado; solo compensa si leer cuesta.

## Mejoras medidas
1. **Límite de II, rango exacto.** Antes: máximo c demostrado para n ≥ 2t. Ahora: para t ≥ 3 se alcanza **si y solo si** se conservan al menos m₀ = ⌊(t−1)/2⌋ piezas. Con t = 8 basta n = 11 en vez de 16. Comprobado con fracciones exactas para t = 3..200, enumerando borrados para t ≤ 8 y con programa lineal para t = 3..14 (`teorema_rango_exacto.py`).
2. **Cuantización de dígitos.** Elección conjunta llevada al redondeo de cada peso con 3 bits uniformes: error de salida 0,546 → 0,139 (−74 %) y 11.034 → 10.768 bytes. El acierto (96,94 → 96,98 %) y la entropía (mejor en 4 de 8 redes) no cambian de forma apreciable. La técnica es conocida (familia GPTQ/AdaRound) y las imágenes de prueba ya estaban usadas.
3. **Prueba que faltaba en III: estabilidad.** En 15 remuestreos de las imágenes, 31 de los 32 píxeles obligatorios lo son siempre; el mínimo es 41 en 14 y 40 en uno. El núcleo es estable para esa medida de covarianza (`estabilidad_nucleo.py`).
4. **Regla de lectura de IV, casi nada.** Ponderar cada árbol por su utilidad para cerrar el voto, elegida en calibración: 36,16 → 36,05 lecturas (−0,11 [−0,18; −0,04]), mismas 360 respuestas. No merece la pena: la regla original está cerca de lo que esta familia puede dar (`lectura_bosque.py`).

### Demostración de la mejora 1
Notación de `Demostracion.md`: r = piezas borradas del grupo, s = piezas conservadas, m = n − t, h(r) = (r−1)(r−t), H = E[h].

**Necesidad.** El ancho solo vale c si H = 0, el mundo A tiene r en {0} o en los mínimos de h, y el B tiene r en {1, t}. Si B no usara r = t, E[r(r−1)] sería 0 y A no podría usar los mínimos (r ≥ 2), contradicción. Luego B tiene masa en tamaños ≥ t, y A debe igualarla. Con r = 0 el tamaño es ≤ m; con el mayor mínimo, r = ⌊t/2⌋+1, es ≤ ⌊t/2⌋+1+m. Por tanto m ≥ t − ⌊t/2⌋ − 1 = ⌊(t−1)/2⌋.

**Suficiencia.** Con m = m₀ (las piezas de más, sin peso), p = 1−c−u, y u = 1/(2(m+1)) si t es impar o 1/(2(m+2)) si es par:

| Masa | Mundo A (r, s) | Mundo B (r, s) | Tamaño |
|---|---|---|---|
| c/m para cada s = 1..m | (0, s) | (1, s−1) | s |
| p | (m+1, 0) | (1, m) | m+1 |
| u | (⌊t/2⌋+1, m) | (t, 0) | t |

Los tamaños coinciden fila a fila y E[r], E[r(r−1)] y E[rs] son iguales; al repartir uniformemente dentro de cada bloque coinciden todos los borrados de una y dos piezas y la curva. Solo A tiene masa en r = 0, y vale c.

## Para la IAG (PHI CORE)
- **Ayuda:** parar cuando ninguna continuación posible cambia la respuesta (IV); guardar todas las soluciones compatibles y no una (III); y el límite de II como aviso: quitar piezas de una en una y por parejas no identifica el sistema, aunque se conserven pocas, así que hay que elegir experimentos de orden mayor.
- **No ayuda:** los ángulos de olor, los porcentajes de dígitos y el piloto de LXVII. Los límites de II–III exigen pesos no negativos y respuestas exactas; con ruido o signos no valen tal cual.
- No he probado nada de esto dentro de `phi_core`.

## Lo que falta
- Sin mirar: informes V–LXVI de `fuentes_texto`, HTML interactivos, manuscrito inglés de III (la demostración general del rango y la cota de 77.558.759), y la parte cuántica y el `olfato.py` de II.
- Leído, no ejecutado: `solver.py`, `algorithm.py`, `recuperar.py`, `intervalos.py`, los C++ y `panel.py` (necesita un libro que no viene). No rehice la cuantización de Qwen (faltan pesos).
- El disco se llenó durante la auditoría (148 MB libres); perdí un JSON, y las cifras de `lectura_bosque.py` están tomadas de su salida en pantalla. Borré solo mis temporales.
