# ¿La capa de salida es un producto o es un flag que ya existe?

**Respuesta corta: hay algo, pero no donde se vende.** A bytes idénticos el códec
gana a los k-quants siempre y por márgenes que crecen al bajar la tasa. Frente a
los tipos que llama.cpp pone de verdad, el ahorro es de **0,12 bits/peso a
5 bits** (irrelevante) y de **0,39–0,50 bits/peso a 3 y 2 bits** (eso sí es un
producto). En el régimen comercial de ~5,4 bits, `Q5_K` **bate al códec cara a
cara** aunque gaste más espacio.

Preregistro en
`/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/PREREGISTRO.md`,
escrito y cerrado antes de medir nada. Datos crudos en
`/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/artefactos/analisis.json`.

---

## 0. La limitación de alcance, antes de cualquier cifra

Qwen2.5-0.5B-Instruct tiene **los pesos atados**. Lo he comprobado sobre el
archivo real: en `model.safetensors` hay 290 tensores y **no existe
`lm_head.weight`**. `model.embed_tokens.weight`, de forma `(151936, 896)` y
**136 134 656 parámetros** (el **27,56 %** de los 494 032 768 del modelo), es a
la vez la tabla de entrada y la matriz que produce los logits. El informe de cada
ejecución lo confirma: 136 134 656 parámetros tocados y 357 898 112 intactos.

Por tanto **esto no es el caso del 7B**. Allí se cuantizó solo la cabeza de
salida dejando la tabla de entrada en alta precisión; aquí cada brazo cambia las
dos cosas a la vez y la degradación medida es la suma de los dos efectos. No es
un matiz: es una diferencia real de alcance, y cualquier extrapolación al 7B
tiene que pasar por un modelo con `lm_head` separado.

Hallazgo colateral que conviene saber: `llamacpp_src/llama-quant.cpp` exige
`ne[0] % 256 == 0` para los k-quants (línea 497). Aquí `ne[0] = 896` y
`896 % 256 = 128`, así que **llama.cpp no podría poner Q5_K/Q4_K/Q3_K/Q2_K/Q6_K
en este tensor**: lo degradaría a un tipo de bloque 32. En este experimento se
les ha aplicado igualmente, sobre el tensor aplanado, porque lo que se compara
son representaciones, no el ejecutable. Esa licencia **favorece al control**.

---

## 1. Qué se midió y cómo

* **Banco**: copia íntegra del banco congelado de `scratchpad/banco` (no se
  reescribió ningún evaluador). Verificación: el control de este experimento
  sobre las 128 ventanas de `dev` reprodujo **exactamente** la perplejidad que
  el banco original ya tenía medida para bf16 (19,498792621487926).
* **Datos**: wikitext-2-raw-v1, revisión `b08601e0…`, partición `test`,
  **512 ventanas × 256 tokens = 131 072 predicciones**,
  `sha256_tokens = 8008734be4436200f70bf322abcc98b3d61fab22d3a5fbf74fb13138e5ac709e`.
  Vocabulario completo, sin filtrar, todas las posiciones puntuadas.
* **Estadístico**: diferencia emparejada por ventana de la log-perplejidad,
  intervalo del 95 % con Bonferroni sobre los **23 contrastes preregistrados**
  (α por contraste = 0,002174), y **siempre la más conservadora de las cuatro
  cotas** del banco (t emparejada, normal con n efectivo, bootstrap iid,
  bootstrap por bloques). Escala de logit fija en 1,0 para todos los brazos.
* **Pesos reconstruidos en memoria**, como `transforms.py`: cuantizar →
  desquantizar → `copy_` sobre el parámetro. No se escribió ningún modelo en
  disco; el pico de uso del scratchpad fue de 223 MB.
* **Determinismo**: el control se ejecutó dos veces. `control_r1` y
  `control_r2` dan **la misma perplejidad hasta el último dígito**
  (22,19444612824988) y **diferencia máxima 0,0** en el NLL de cada una de las
  512 ventanas. `banco verificar` da `integro: true` en las seis ejecuciones
  comprobadas. **Ninguna cifra de este informe se dio antes de ese control.**

---

## 2. Tabla principal

Los bytes y los bits/peso están calculados del **plan de empaquetado**, no
estimados: `bytes = (136 134 656 / periodo) × bytes_por_periodo`, con el período
y el coste de cada geometría leídos de la especificación. El cuantizador los
declara en cada ejecución y el análisis **aborta** si no coinciden con los del
preregistro; coinciden.

### Tabla principal — 512 ventanas x 256 tokens = 131072 predicciones, escala de logit 1,0

| variante | bytes del tensor | bits/peso | PPL | degrad. vs control | IC 95% Bonferroni (M=23) | ¿cruza el 2 % tras Bonferroni? | err. rel. Frobenius | acierto top-1 |
|---|---:|---:|---:|---:|---|:--:|---:|---:|
| **control bf16 sin cuantizar** | 272269312 | 16.0000 | **22.194446** | — | — | — | 0 | 0.41961 |
| Q6_K | 111672960 | 6.56250 | 22.132969 | -0.277 % | [-0.438 %, -0.116 %] | no | 0.018184 | 0.42047 |
| Q5_K | 93592576 | 5.50000 | 22.301455 | +0.482 % | [+0.288 %, +0.685 %] | no | 0.036569 | 0.41833 |
| códec b=5 | 87211264 | 5.12500 | 22.397142 | +0.913 % | [+0.686 %, +1.141 %] | no | 0.039413 | 0.41729 |
| k-quant bytes idénticos b=5 | 87211264 | 5.12500 | 22.605848 | +1.854 % | [+1.608 %, +2.109 %] | **sí** | 0.051048 | 0.41644 |
| Q4_K | 76575744 | 4.50000 | 22.684018 | +2.206 % | [+1.590 %, +2.826 %] | **sí** | 0.073081 | 0.41547 |
| int4 g128 (geometría GPTQ) | 70726208 | 4.15625 | 24.126128 | +8.703 % | [+8.066 %, +9.344 %] | **sí** | 0.104816 | 0.40555 |
| códec b=4 | 70194432 | 4.12500 | 23.179448 | +4.438 % | [+3.884 %, +4.995 %] | **sí** | 0.077591 | 0.41252 |
| k-quant bytes idénticos b=4 | 70194432 | 4.12500 | 23.559109 | +6.149 % | [+5.690 %, +6.609 %] | **sí** | 0.101724 | 0.41014 |
| Q3_K | 58495360 | 3.43750 | 25.922772 | +16.798 % | [+15.539 %, +18.071 %] | **sí** | 0.155928 | 0.39741 |
| códec b=3 | 53177600 | 3.12500 | 25.669133 | +15.656 % | [+14.671 %, +16.649 %] | **sí** | 0.152320 | 0.40082 |
| k-quant bytes idénticos b=3 | 53177600 | 3.12500 | 29.229314 | +31.697 % | [+28.683 %, +34.781 %] | **sí** | 0.202903 | 0.37331 |
| Q2_K | 44669184 | 2.62500 | 40.668562 | +83.238 % | [+75.093 %, +91.760 %] | **sí** | 0.289510 | 0.33983 |
| códec b=2 | 36160768 | 2.12500 | 40.605993 | +82.956 % | [+78.417 %, +87.610 %] | **sí** | 0.295707 | 0.33074 |
| k-quant bytes idénticos b=2 | 36160768 | 2.12500 | 75.390015 | +239.680 % | [+209.675 %, +272.592 %] | **sí** | 0.398236 | 0.28422 |

---

## 3. H1 en una frase, sin rodeos

**A bytes idénticos, sí: el códec a 5,125 bits/peso (87 211 264 B) da una
perplejidad un 0,932 % menor que el k-quant de exactamente los mismos bytes
—IC del 95 % corregido por Bonferroni [+0,553 %, +1,312 %], excluye el cero—.
Frente al `Q5_K` real, no: `Q5_K` (5,5 bits, 93 592 576 B, un 7,3 % más de
espacio) bate al códec por un 0,427 % —IC [−0,738 %, −0,115 %], también excluye
el cero—.** Traducido a la curva: el códec a 5,125 bits vale **5,248 bits** de
k-quant real, es decir un ahorro de **0,123 bits/peso**. Eso está por debajo del
umbral de relevancia de 0,25 bits/peso que el preregistro fijó antes de medir, y
muy por debajo del salto entre tipos consecutivos de llama.cpp (≈1 bit). En el
régimen que sostiene la afirmación comercial, **el códec no compra nada que el
catálogo de llama.cpp no tenga ya**.

H2 queda **parcialmente confirmada**, con el mismo patrón: el códec a 4,125 bits
gana al k-quant de bytes idénticos (+1,638 %, IC [+0,941 %, +2,340 %]) y gana con
holgura al entero de 4 bits con grupo 128 de geometría GPTQ (+4,084 %,
IC [+3,237 %, +4,939 %], y además con 531 776 bytes menos); pero pierde contra
`Q4_K` (−2,137 %, IC [−2,805 %, −1,466 %]), que gasta un 9,1 % más.

H3 queda **confirmada, y con margen**: el margen a bytes idénticos pasa de
+0,932 % a 5 bits a **+13,870 %** a 3 bits y **+85,662 %** a 2 bits. La diferencia
de diferencias, emparejada por ventana, es +0,120608 en log
(IC [+0,108540, +0,132391]) entre 3 y 5 bits y +0,609484
(IC [+0,565154, +0,650334]) entre 2 y 5 bits: los dos intervalos excluyen el cero
por arriba. La pendiente lo dice igual de claro: **−0,1887 en log PPL por bit**
para el códec frente a **−0,3829** para los k-quants de bytes idénticos. La curva
del códec es la mitad de inclinada.

---

## 4. La cifra vendible: bits ahorrados

| régimen | ahorro frente a k-quant de bytes idénticos | ahorro frente a la curva `Qx_K` real |
|---|---:|---:|
| 5,125 bits | +0,225 bits/peso *(extrapolado)* | **+0,123 bits/peso** |
| 4,125 bits | +0,393 bits/peso | **+0,203 bits/peso** |
| 3,125 bits | +0,602 bits/peso | **+0,391 bits/peso** |
| 2,125 bits | +0,653 bits/peso | **+0,503 bits/peso** |

La columna que importa comercialmente es la de la derecha: `Qx_K` es lo que
llama.cpp instala de verdad. **El ahorro crece monótonamente al bajar la tasa**:
pasa de ser despreciable a 5 bits (0,12) a ser medio tipo de llama.cpp a 2–3 bits
(0,39–0,50). El criterio de éxito que el preregistro fijó antes de medir
—«ganar a bytes idénticos con intervalo que excluya el cero **y** ahorrar
≥ 0,25 bits/peso frente a la curva `Qx_K` real en el régimen de 3 bits»— **se
cumple**: 0,391 bits/peso.

Dos cara a cara del régimen bajo lo confirman desde otro ángulo, aunque no
alcancen significación:

* códec b=3 (53 177 600 B) frente a **Q3_K** (58 495 360 B, un **10 % más**):
  la perplejidad es un 0,988 % mejor para el códec, IC [−0,478 %, +2,475 %].
  **No resuelto**, pero lo relevante es que son equivalentes gastando un 10 %
  menos.
* códec b=2 (36 160 768 B) frente a **Q2_K** (44 669 184 B, un **23,5 % más**):
  +0,154 %, IC [−2,872 %, +3,274 %]. **No resuelto**, y lo mismo: empate a
  calidad con casi una cuarta parte menos de espacio.

Sobre el modelo entero, con solo este tensor cuantizado y el resto en bfloat16:
el códec a b=3 deja el modelo en **12,453 bits/parámetro** (−22,17 % de bytes de
tensores) frente a **12,539** de Q3_K (−21,63 %). La diferencia entre los dos, al
nivel del modelo completo, es del **0,54 %** del tamaño. Ese es el tamaño real del
premio en este modelo: el tensor es solo el 27,6 % de los parámetros.

---

## 5. ¿Coincide el orden en error de pesos con el orden en perplejidad?

**Sí, casi perfectamente — y esa es la noticia, porque era lo que no se podía dar
por hecho.** La correlación de rangos entre error relativo de Frobenius y
perplejidad sobre los 14 brazos cuantizados es **0,9956**, con **1 par
discordante de 91**.

A bytes idénticos el orden coincide en los cuatro regímenes sin excepción: el
códec gana en pesos y gana en perplejidad en b = 2, 3, 4 y 5.

La única inversión es informativa y minúscula: **`Q2_K` tiene menor error de pesos
que el códec b=2 (0,289510 frente a 0,295707) y sin embargo peor perplejidad
(40,669 frente a 40,606)**. Es una inversión real del orden, pero la diferencia
en perplejidad (0,154 %) está muy por debajo de lo que estos datos resuelven en
ese contraste, así que **no se puede declarar un ganador ahí**. Lo correcto es
decir que son indistinguibles.

Conclusión para el aviso del otro auditor: en **este** conjunto de brazos el error
de reconstrucción de pesos **sí** predice el orden en perplejidad. Pero hay que
leer el alcance con cuidado: todos estos brazos son **cuantizadores sin datos de
calibración**. El aviso del auditor era sobre AWQ y GPTQ, que usan activaciones
para decidir dónde gastar precisión, y **ninguno de los dos está aquí**: el brazo
«int4 g128» implementa la *geometría* de empaquetado de GPTQ pero el *algoritmo*
RTN, sin compensación por Hessiana (razón declarada en el preregistro: con pesos
atados, la entrada de este tensor como tabla de embeddings es un selector
one-hot y la Hessiana de GPTQ no está definida para esa mitad del uso). **La
pregunta de si un método con calibración rompe la correspondencia sigue abierta;
este experimento no la toca.**

---

## 6. Potencia: qué se resolvió y qué no

`N = 512` se fijó antes de evaluar nada en `test`, a partir de un piloto en `dev`
(regla y desviación documentadas en §A3 del preregistro). Dispersiones
emparejadas medidas y resolución alcanzada: tabla completa al final.

* El emparejamiento por ventana reduce la dispersión por un factor de **3,5 a
  55** según el par; la correlación ventana a ventana va de 0,954 a 0,9997. Sin
  emparejar, nada de esto sería resoluble.
* **Resueltos al 1 %**: todos los contrastes del régimen alto y medio, incluidos
  los tres que deciden H1 y H2 (`n` necesario 52, 39, 185 frente a 512
  disponibles).
* **No resolubles al 1 % con 512 ventanas, y así se declara**:
  `codec2 vs control` (haría falta n = 1352), `q2k vs control` (1979),
  `kqeq3 vs control` (674), `kqeq2 vs control` (5878),
  `codec3 vs kqeq3` (692), `codec2 vs kqeq2` (5123), `codec2 vs q2k` (2290).
  En todos ellos salvo los dos últimos el **efecto es enorme** (del 16 % al
  240 %) y el intervalo lo separa del cero sin problema: lo que no se resuelve
  es el 1 %, no el signo. **En `codec3 vs q3k` y `codec2 vs q2k` no se declara
  ganador**: los intervalos contienen el cero.
* La partición `test` solo rinde 1147 ventanas de L = 256, así que ni
  agotándola se resolvería el 1 % en `kqeq2 vs control` o `codec2 vs kqeq2`.
  Eso exige otra partición o ventanas más largas.

---

## 7. Lo que no pude medir, dicho sin adornos

1. **No medí el caso del 7B ni ningún modelo con `lm_head` separado.** En este
   modelo el tensor del vocabulario es la entrada *y* la salida. Es la
   limitación mayor y no tiene arreglo dentro de este modelo.
2. **No medí GPTQ ni AWQ de verdad.** Sin compensación por Hessiana no son
   GPTQ/AWQ, son RTN con su empaquetado. La pregunta abierta de §5 queda abierta.
3. **`Q6_K`, `Q3_K` y `Q2_K` son reimplementaciones reconstruidas de
   `ggml-quants.c`**, no verificadas bit a bit contra el C original, porque ese
   archivo no está en el sandbox y no descargué nada. En particular, las
   versiones recientes de llama.cpp usan `make_qkx3_quants` para `Q2_K` con otros
   parámetros que los que usé. `Q4_K` y `Q5_K` —los controles que deciden H1 y
   H2— **no** sufren esta limitación: vienen de `wl.py`, con la
   reimplementación de `make_qkx2_quants` ya validada.
4. **No hay prueba de recarga equivalente.** Todo son simulaciones
   desquantizadas en memoria: los pesos vuelven a bfloat16 antes de la
   inferencia. **De aquí no se puede citar un bits/parámetro de un archivo**, solo
   los bytes del plan de empaquetado. Nadie ha demostrado todavía que un payload
   del códec se recargue y reproduzca estos números.
5. **No se contabiliza el descodificador.** El códec necesita una transformada de
   Hadamard de 128 y un libro de códigos en el camino de lectura que los
   k-quants no necesitan; `banco bits` no puede verlo porque no vive en el
   directorio del modelo. Tampoco medí velocidad, memoria al servir ni energía.
6. **Una sola tarea, un solo corpus, un solo modelo.** Perplejidad sobre
   wikitext-2. Nada de tareas posteriores. Y un aviso que sale de los propios
   datos: **`Q6_K` sale mejor que el control sin cuantizar** (−0,277 %, IC
   [−0,438 %, −0,116 %], excluye el cero). Cerca del techo de la curva, el ruido
   de cuantización puede *mejorar* la perplejidad en wikitext; eso convierte la
   «degradación frente al control» en una vara poco fiable por encima de ~5,5
   bits, y es una razón más para no sostener la afirmación comercial sobre la
   comparación de alta tasa.
7. **Desviación del preregistro, declarada**: se usó la geometría estándar de
   superbloque 256 para los `Qx_K` en vez de la alineada a fila que la regla
   literal pedía; motivo y números en §A2 del preregistro. El efecto es de la
   cuarta cifra decimal (≤ 0,22 % relativo en el error) y no cambia ninguna
   conclusión. También se declara que el criterio literal de A1 («error máximo
   0» entre codificador y decodificador independiente) no se cumplió: hay
   diferencias de ~10⁻⁸, que son el epsilon de float32 porque el codificador en C
   hace la Hadamard inversa en float32 y el decodificador independiente en
   float64. Los códigos son idénticos.

---

## 8. Qué falta para que esto valga en el 7B

En orden de importancia:

1. **Un modelo con `lm_head` separado** (el propio Qwen2.5-7B, o Llama-3-8B).
   Sin eso no se puede atribuir nada a la cabeza de salida, que es exactamente lo
   que el producto afirma. Este experimento, tal cual, mide «cuantizar el 27,6 %
   del modelo que hace de entrada y salida a la vez».
2. **La prueba de recarga equivalente.** Un payload del códec escrito en disco,
   un cargador que lo lea y una perplejidad que coincida con la simulación
   desquantizada hasta el dígito. Mientras falte, los bits/peso son un plan, no
   un archivo.
3. **Resolver el problema de divisibilidad.** `ne[0] = 896` no es múltiplo de 256
   y llama.cpp no aplicaría k-quants a este tensor; en el 7B `n_embd = 3584`
   sí lo es, así que allí la comparación será contra un `Q5_K` que el ejecutable
   pone de verdad. Eso hace el control **más duro**, no más blando.
4. **GPTQ y AWQ reales, con calibración**, para cerrar la pregunta de §5. En un
   modelo con cabeza separada sí están bien definidos sobre `lm_head`.
5. **Medir dónde está el premio.** El régimen de 2–3 bits es donde el códec gana
   (0,39–0,50 bits/peso). Pero a 3 bits este tensor ya cuesta un **+15,7 %** de
   perplejidad, y a 2 bits un **+83 %**: nadie envía eso. La pregunta de producto
   no es «¿gana el códec a 3 bits?» —gana— sino **«¿existe algún punto de la
   curva donde el códec gane y la degradación siga siendo aceptable?»**. En este
   modelo, en el único régimen con degradación tolerable (≤ 2 %, que aquí solo
   alcanzan Q6_K, Q5_K y el códec b=5), el ahorro es de 0,12 bits/peso. **Esa es
   la pregunta que decide si hay producto, y este experimento la contesta que no
   para el 0,5B con pesos atados.**
6. **Más ventanas o ventanas más largas** si se quiere resolver el 1 % en el
   régimen de 2 bits: wikitext-2 `test` no da para ello.

---

## 9. Veredicto frente a los criterios preregistrados

El preregistro fijó, antes de medir, dos listas de condiciones.

**«Es un flag que ya existe»** se habría declarado si (a) el códec a 5,125 b
fuese peor que el k-quant de bytes idénticos *y* que `Q5_K` con intervalos que
excluyan el cero, o (b) el margen a bytes idénticos fuese < 0,5 % en todos los
regímenes, o (c) el ahorro frente a `Qx_K` fuese < 0,25 bits/peso en todos los
regímenes. **Ninguna se cumple**: (a) gana al de bytes idénticos; (b) el margen
va del 0,93 % al 85,7 %; (c) a 3 y 2 bits el ahorro es 0,391 y 0,503.

**«Hay producto, al menos en este tensor y este modelo»** se declararía si el
códec gana a bytes idénticos con intervalo que excluye el cero **y** el ahorro
interpolado frente a `Qx_K` es ≥ 0,25 bits/peso en el régimen de 3 bits.
**Las dos se cumplen** (+0,932 % con IC [+0,553 %, +1,312 %]; 0,391 bits/peso).

Así que el veredicto preregistrado es **«hay producto»** — con la letra pequeña
que el propio preregistro obligaba a leer: el producto está en el régimen de
2–3 bits, que en este modelo cuesta entre un 16 % y un 83 % de perplejidad, y
**no** en el régimen de ~5,4 bits donde vive la afirmación comercial, donde
`Q5_K` gana cara a cara y el ahorro interpolado es de 0,12 bits/peso.

---

# Anexo — todas las tablas

### Contrastes cara a cara (margen positivo = gana el códec)

| contraste | bytes códec | bytes rival | margen PPL a favor del códec | IC 95 % Bonferroni | σ_d | semianchura | veredicto |
|---|---:|---:|---:|---|---:|---:|---|
| H1_codec5_vs_kqeq5 | 87211264 | 87211264 | +0.932 % | [+0.553 %, +1.312 %] | 0.01820 | 0.248 % | gana el códec |
| H1b_codec5_vs_q5k | 87211264 | 93592576 | -0.427 % | [-0.738 %, -0.115 %] | 0.01578 | 0.215 % | gana el k-quant |
| H2_codec4_vs_kqeq4 | 70194432 | 70194432 | +1.638 % | [+0.941 %, +2.340 %] | 0.03457 | 0.472 % | gana el códec |
| H2b_codec4_vs_q4k | 70194432 | 76575744 | -2.137 % | [-2.805 %, -1.466 %] | 0.02843 | 0.388 % | gana el k-quant |
| H2c_codec4_vs_int4g128 | 70194432 | 70726208 | +4.084 % | [+3.237 %, +4.939 %] | 0.03215 | 0.439 % | gana el códec |
| H3_codec3_vs_kqeq3 | 53177600 | 53177600 | +13.870 % | [+11.973 %, +15.798 %] | 0.06696 | 0.916 % | gana el códec |
| H3b_codec3_vs_q3k | 53177600 | 58495360 | +0.988 % | [-0.478 %, +2.475 %] | 0.05419 | 0.741 % | no resuelto |
| codec2_vs_kqeq2 | 36160768 | 36160768 | +85.662 % | [+72.605 %, +99.707 %] | 0.18228 | 2.513 % | gana el códec |
| codec2_vs_q2k | 36160768 | 44669184 | +0.154 % | [-2.872 %, +3.274 %] | 0.12187 | 1.673 % | no resuelto |

### Curvas tasa–perplejidad

**codec** — pendiente -0.18870 en log PPL por bit

| brazo | bits/peso | PPL |
|---|---:|---:|
| codec2 | 2.12500 | 40.605993 |
| codec3 | 3.12500 | 25.669133 |
| codec4 | 4.12500 | 23.179448 |
| codec5 | 5.12500 | 22.397142 |

**kqeq** — pendiente -0.38291 en log PPL por bit

| brazo | bits/peso | PPL |
|---|---:|---:|
| kqeq2 | 2.12500 | 75.390015 |
| kqeq3 | 3.12500 | 29.229314 |
| kqeq4 | 4.12500 | 23.559109 |
| kqeq5 | 5.12500 | 22.605848 |

**kquant_real** — pendiente -0.13350 en log PPL por bit

| brazo | bits/peso | PPL |
|---|---:|---:|
| q2k | 2.62500 | 40.668562 |
| q3k | 3.43750 | 25.922772 |
| q4k | 4.50000 | 22.684018 |
| q5k | 5.50000 | 22.301455 |
| q6k | 6.56250 | 22.132969 |

### Equivalencia en bits (¿cuántos bits de k-quant compra el códec?)

| brazo del códec | bits | PPL | bits equivalentes de kq-igual-bytes | ahorro | bits equivalentes de Qx_K real | ahorro | ¿extrapolado? |
|---|---:|---:|---:|---:|---:|---:|:--:|
| codec2 | 2.12500 | 40.605993 | 2.7780 | +0.6530 | 2.6278 | +0.5028 | kq:False Qx:False |
| codec3 | 3.12500 | 25.669133 | 3.7273 | +0.6023 | 3.5158 | +0.3908 | kq:False Qx:False |
| codec4 | 4.12500 | 23.179448 | 4.5183 | +0.3933 | 4.3280 | +0.2030 | kq:False Qx:False |
| codec5 | 5.12500 | 22.397142 | 5.3496 | +0.2246 | 5.2483 | +0.1233 | kq:True Qx:False |

### H3 — diferencia de diferencias

| comparación | margen en la tasa baja | margen en la tasa alta | DiD (log) | IC 95 % Bonferroni | ¿crece al bajar la tasa? |
|---|---:|---:|---:|---|:--:|
| margen_b3_menos_margen_b5 | +13.870 % | +0.932 % | +0.120608 | [+0.108540, +0.132391] | **sí** |
| margen_b2_menos_margen_b5 | +85.662 % | +0.932 % | +0.609484 | [+0.565154, +0.650334] | **sí** |
| margen_b2_menos_margen_b4 | +85.662 % | +1.638 % | +0.602513 | [+0.557674, +0.643612] | **sí** |
| margen_b3_menos_margen_b4 | +13.870 % | +1.638 % | +0.113636 | [+0.100809, +0.126297] | **sí** |

### Frobenius vs perplejidad, a bytes idénticos

| b | bytes | err. Frobenius códec | err. Frobenius kq-eq | gana en pesos | PPL códec | PPL kq-eq | gana en PPL | ¿coincide el orden? |
|---:|---:|---:|---:|---|---:|---:|---|:--:|
| 2 | 36160768 | 0.295707 | 0.398236 | codec | 40.605993 | 75.390015 | codec | sí |
| 3 | 53177600 | 0.152320 | 0.202903 | codec | 25.669133 | 29.229314 | codec | sí |
| 4 | 70194432 | 0.077591 | 0.101724 | codec | 23.179448 | 23.559109 | codec | sí |
| 5 | 87211264 | 0.039413 | 0.051048 | codec | 22.397142 | 22.605848 | codec | sí |

Correlación de rangos (Spearman) entre error de Frobenius y perplejidad sobre los 14 brazos cuantizados: **0.9956**. Pares discordantes: **1 de 91**.

| brazo A | brazo B | Frobenius A | Frobenius B | PPL A | PPL B |
|---|---|---:|---:|---:|---:|
| codec2 | q2k | 0.295707 | 0.289510 | 40.605993 | 40.668562 |

### Potencia alcanzada por contraste

| contraste | σ_d | corr. ventana a ventana | reducción por emparejar | semianchura IC | n para resolver 1 % | ¿resoluble al 1 % con 512? |
|---|---:|---:|---:|---:|---:|:--:|
| codec5_vs_control | 0.01349 | 0.999445 | 42.4 | 0.184 % | 29 | sí |
| q5k_vs_control | 0.01327 | 0.999462 | 43.1 | 0.181 % | 28 | sí |
| q6k_vs_control | 0.01033 | 0.999675 | 55.3 | 0.141 % | 17 | sí |
| int4g128_vs_control | 0.02621 | 0.998016 | 22.0 | 0.358 % | 106 | sí |
| codec4_vs_control | 0.02233 | 0.998527 | 25.7 | 0.305 % | 77 | sí |
| q4k_vs_control | 0.02173 | 0.998582 | 26.4 | 0.296 % | 73 | sí |
| codec3_vs_control | 0.04244 | 0.995325 | 13.7 | 0.580 % | 278 | sí |
| q3k_vs_control | 0.04342 | 0.995165 | 13.4 | 0.593 % | 291 | sí |
| codec2_vs_control | 0.09363 | 0.979462 | 6.4 | 1.283 % | 1352 | **NO** |
| q2k_vs_control | 0.11327 | 0.979811 | 5.5 | 1.554 % | 1979 | **NO** |
| kqeq5_vs_control | 0.01610 | 0.999216 | 35.6 | 0.219 % | 40 | sí |
| kqeq4_vs_control | 0.02845 | 0.997645 | 20.3 | 0.388 % | 125 | sí |
| kqeq3_vs_control | 0.06607 | 0.990470 | 9.0 | 0.904 % | 674 | **NO** |
| kqeq2_vs_control | 0.19524 | 0.960517 | 3.5 | 2.694 % | 5878 | **NO** |
| H1_codec5_vs_kqeq5 | 0.01820 | 0.998997 | 31.5 | 0.248 % | 52 | sí |
| H1b_codec5_vs_q5k | 0.01578 | 0.999241 | 36.3 | 0.215 % | 39 | sí |
| H2_codec4_vs_kqeq4 | 0.03457 | 0.996441 | 16.7 | 0.472 % | 185 | sí |
| H2b_codec4_vs_q4k | 0.02843 | 0.997572 | 20.3 | 0.388 % | 125 | sí |
| H2c_codec4_vs_int4g128 | 0.03215 | 0.996923 | 18.0 | 0.439 % | 160 | sí |
| H3_codec3_vs_kqeq3 | 0.06696 | 0.988540 | 9.0 | 0.916 % | 692 | **NO** |
| H3b_codec3_vs_q3k | 0.05419 | 0.991674 | 11.0 | 0.741 % | 453 | sí |
| codec2_vs_kqeq2 | 0.18228 | 0.954644 | 3.9 | 2.513 % | 5123 | **NO** |
| codec2_vs_q2k | 0.12187 | 0.967392 | 5.3 | 1.673 % | 2290 | **NO** |

---

## Nota de limpieza de disco

El scratchpad estaba al límite (1,7 GB libres, siete agentes más trabajando). Tras
cerrar el análisis se borraron de las 19 ejecuciones los dos archivos
voluminosos (`parcial.jsonl`, 163 MB, y `nll_por_token.npy`, 59 MB), que solo
sirven para reanudar y para análisis por token y **no entran en ninguna cifra de
este informe**. Se conservan íntegros `config.json`, `manifiesto.json`,
`resultado.json`, `nll_por_ventana.npy` y `aciertos_por_ventana.npy`, que son
los que alimentan el análisis: 1,4 MB en total. `banco verificar` siguió dando
`integro: true`. Para rehacer el análisis desde cero basta volver a lanzar
`todo.sh` con el mismo `.npz` de ventanas.

## Dónde está cada cosa

| archivo | qué es |
|---|---|
| `/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/PREREGISTRO.md` | preregistro cerrado antes de medir, con sus apéndices A1–A3 |
| `/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/INFORME.md` | este informe |
| `/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/artefactos/analisis.json` | todos los números, crudos |
| `/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/artefactos/a1_a2.json` | verificación del códec en b=5 y barrido de geometrías |
| `/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/artefactos/tablas.md` | las tablas sueltas |
| `/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/artefactos/bits_control.json` | contabilidad de bits del directorio del control |
| `/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/lib/cuant.py` | los cuantizadores nuevos (Q6_K, Q3_K, Q2_K, int4 g128, troceado) |
| `/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/banco/transforms.py` | el banco original más el brazo `vocab:<nombre>` |
| `/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/analiza.py`, `tablas.py`, `todo.sh`, `lanzar.sh`, `correr.py`, `verificar_a1_a2.py` | el tubo completo, reejecutable |
| `/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/ventanas/test_n512_L256.npz` | las 512 ventanas congeladas |
| `/private/tmp/claude-501/s/042050857586/scratchpad/decisivo/ejecuciones/` | las 19 ejecuciones con sus manifiestos |
