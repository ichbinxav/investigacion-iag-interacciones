# Preregistro — ¿la capa de salida es un producto o es un flag que ya existe?

**Escrito antes de medir nada.** Ninguna cifra de perplejidad ni de error de
pesos de este experimento existía cuando se escribió este archivo. La única
información previa usada para diseñarlo son medidas de *otros* tensores
(`q_proj`, `down_proj`) y de un corte de 3,67 M pesos de `embed_tokens` hechas
por un auditor anterior en `scratchpad/codec/`, y los tiempos de ejecución del
banco en `scratchpad/banco/`.

Fecha de escritura: 2026-12-22.
Directorio de trabajo: `/private/tmp/claude-501/s/042050857586/scratchpad/decisivo`.

---

## 0. Limitación de alcance que hay que declarar desde el principio

Qwen2.5-0.5B-Instruct tiene **los pesos atados** (`tie_word_embeddings: true`).
`model.embed_tokens.weight` y la capa de salida **son el mismo tensor**:

| | |
|---|---|
| forma | `(151936, 896)` |
| parámetros | **136 134 656** |
| fracción del modelo (494 032 768 par.) | **27,56 %** |
| `lm_head.weight` separado | **no existe** |

Consecuencia: **este experimento no reproduce el caso del 7B**, donde se
cuantizó solo la cabeza de salida dejando intacta la tabla de entrada. Aquí,
cambiar ese tensor cambia a la vez (a) la tabla de embeddings que alimenta la
capa 0 y (b) la matriz que produce los logits. Cualquier degradación medida es
la suma de los dos efectos y **no es atribuible a la cabeza de salida sola**.
Es una diferencia real de alcance, no un detalle de implementación; se repetirá
en las conclusiones.

Limitación adicional detectada al leer `llamacpp_src/llama-quant.cpp` (línea
497: `return blck <= 1 || t->ne[0] % blck == 0;`): los k-quants exigen que la
primera dimensión sea múltiplo de 256. Aquí `ne[0] = 896` y `896 % 256 = 128`,
así que **llama.cpp no podría aplicar Q5_K/Q4_K/Q3_K/Q2_K/Q6_K a este tensor
tal cual**: lo degradaría a un tipo de bloque 32. En este experimento se les
aplica igualmente (ver §3) porque el objetivo es comparar *representaciones*, no
reproducir el ejecutable; eso favorece al control, no al códec.

---

## 1. Hipótesis

* **H1** — A igualdad de bytes en el tensor del vocabulario, el códec da menor
  perplejidad que `Q5_K`.
* **H2** — A igualdad de bytes, el códec da menor perplejidad que `Q4_K` y que
  entero de 4 bits con grupo 128 (geometría GPTQ).
* **H3 (la decisiva)** — La ventaja del códec **crece al bajar la tasa**: el
  margen a 3 bits es mayor que el margen a 5 bits.

---

## 2. Medidas

**Principal — perplejidad.** Sobre ventanas congeladas de la partición `test`
de wikitext-2-raw-v1 (revisión `b08601e0…`), tokenizadas con el tokenizador del
propio modelo, vocabulario completo sin filtrar, todas las posiciones
puntuadas. Comparación **emparejada por ventana** con el estadístico del banco:

    d_i = NLL_candidato(ventana i) − NLL_control(ventana i)
    degradación relativa = exp(media(d)) − 1

Intervalo del 95 % con **corrección de Bonferroni** por los 23 contrastes
declarados en §5. Se publican las cuatro cotas del banco (t emparejada, normal
con n efectivo, bootstrap iid, bootstrap por bloques) y **el veredicto usa
siempre la más conservadora**. Escala de logit **fija en 1,0 para todos los
brazos** (política `--escala 1.0`); no se elige escala por modelo.

**Secundaria — error relativo de Frobenius** sobre el tensor:
`‖W − Ŵ‖_F / ‖W‖_F`, calculado en float64 sobre el tensor completo. Sirve para
contestar si el orden en reconstrucción de pesos coincide con el orden en
perplejidad. Ese contraste es el punto 4 del informe y se decide *solo* por
comparación de órdenes (Spearman + inversiones explícitas), no por significación.

**Terciaria, informativa, sin contraste declarado:** acierto top-1 (invariante
a la escala de logit).

---

## 3. Los brazos

Todos los brazos tocan **únicamente** `model.embed_tokens.weight` (y por tanto
también la capa de salida, por el atado). El resto del modelo queda en bfloat16
intacto. Los pesos se reconstruyen **en memoria** (cuantizar → desquantizar →
`copy_` sobre el parámetro); no se escribe ningún modelo en disco. Por eso
**no se puede citar un bits/parámetro del modelo completo** a partir de estas
ejecuciones: lo que se declara abajo son los bytes **de la representación del
tensor**, calculados del plan de empaquetado, no estimados ni medidos en disco.

Bytes exactos, con `N = 136 134 656` parámetros:

| # | brazo | geometría | bytes del tensor | bits/peso |
|---|---|---|---|---|
| 1 | **códec b=5** | trellis + Hadamard 128, 16·5+2 = 82 B/128 pesos | **87 211 264** | **5,125** |
| 2 | **Q5_K** | sub 32, escalas/mín 6 b, d/dmin fp16 por 256 → 176 B/256 | **93 592 576** | **5,500** |
| 3 | **Q6_K** | sub 16, escalas int8, d fp16 por 256 → 210 B/256 | **111 672 960** | **6,5625** |
| 4 | **int4 g128 (GPTQ)** | 4 b + escala fp16 + cero de 4 b por grupo de 128 | **70 726 208** | **4,15625** |
| 5 | **control bf16** | sin cuantizar | 272 269 312 | 16,0 |
| 6 | **códec b=3** | 50 B/128 | **53 177 600** | **3,125** |
| 7 | **Q3_K** | sub 16, 3 b simétrico, escalas 6 b, d fp16 → 110 B/256 | **58 495 360** | **3,4375** |
| 8 | **códec b=2** | 34 B/128 | **36 160 768** | **2,125** |
| 9 | **Q2_K** | sub 16, escalas/mín 4 b, d/dmin fp16 → 84 B/256 | **44 669 184** | **2,625** |
| 10 | **códec b=4** | 66 B/128 | **70 194 432** | **4,125** |
| 11 | **Q4_K** | sub 32, escalas/mín 6 b, d/dmin fp16 → 144 B/256 | **76 575 744** | **4,500** |
| 12 | **kq-igual-bytes b=5** | superbloque 512, sub 128, escala y mín de 4 b, d/dmin fp16 → 328 B/512 | **87 211 264** | **5,125** |
| 13 | **kq-igual-bytes b=4** | ídem, 264 B/512 | **70 194 432** | **4,125** |
| 14 | **kq-igual-bytes b=3** | ídem, 200 B/512 | **53 177 600** | **3,125** |
| 15 | **kq-igual-bytes b=2** | ídem, 136 B/512 | **36 160 768** | **2,125** |

Ningún `Qx_K` de llama.cpp cae exactamente en los bytes del códec: todos gastan
**más**. Por eso se añaden los brazos 12–15, que son k-quants con el **mismo
algoritmo** (`make_qkx2_quants`) a **bytes idénticos bit a bit** al códec. Son
los controles que contestan literalmente a «a igualdad de bytes». Los brazos
2, 7, 9, 11 contestan a «frente al tipo que llama.cpp usa de verdad», que gasta
más y por tanto debería ir mejor. **Se informan las dos cosas**, y además la
curva tasa–perplejidad interpolada, que es lo único justo cuando las tasas no
coinciden.

### Procedencia del código de cada brazo

* Códec: `codec.cpp` del zip auditado, recompilado aquí con
  `clang++ -std=c++17 -O3 -shared -fPIC`. Se levanta la restricción `b ∈ {2,3,4}`
  del envoltorio de Python para admitir `b = 5`; el formato de empaquetado
  (`16b+2` bytes, código de `b` bits) es general en `b` y se **verificará** con
  el decodificador independiente de `wl.py` antes de medir (criterio: error
  máximo 0 entre el `y` que devuelve el codificador y el decodificado desde los
  bytes, para `b = 2,3,4,5`). Si esa verificación falla, el brazo 1 se retira y
  se declara.
* `Q4_K`, `Q5_K`, kq-igual-bytes: `q_kquant_llamacpp_fiel` y
  `q_kquant_mismos_bytes_fiel` de `scratchpad/codec/wl.py`, con
  `_make_qkx2` (reimplementación fiel y vectorizada de `make_qkx2_quants`, ya
  validada por otro agente). **No se reimplementa.**
* `Q6_K`, `Q3_K`, `Q2_K`: requieren `make_qx_quants` (simétrica) y los
  parámetros propios de Q2_K, que **no** están en `wl.py`. Se implementan aquí,
  vectorizados, a partir de la especificación de la geometría de almacenamiento
  leída en `llamacpp_src/quants.py` (que sí está en el sandbox y contiene los
  desempaquetadores exactos) y del algoritmo de `ggml-quants.c`
  **reconstruido de memoria**, porque ese archivo no está en el sandbox y no se
  descarga nada. Se declara como limitación: `Q6_K`, `Q3_K` y `Q2_K` son
  reimplementaciones no verificadas bit a bit contra el C original. `Q4_K` y
  `Q5_K`, que son los controles que deciden H1 y H2, **no** sufren esa
  limitación.
* int4 g128: redondeo al vecino más próximo asimétrico por grupo de 128 con la
  **geometría de empaquetado** de GPTQ/AutoGPTQ. **No** implementa la
  compensación de error por Hessiana de GPTQ. Motivo declarado: con pesos
  atados, el «input» de este tensor como tabla de embeddings es un selector
  one-hot y la Hessiana de GPTQ no está definida para esa mitad del uso. Se
  informará como «geometría GPTQ, algoritmo RTN», sin llamarlo GPTQ a secas.

### Regla pre-especificada de geometría de los k-quants

`ne[0] = 896` no es múltiplo de 256. Para los brazos 2, 3, 7, 9, 11 hay dos
geometrías posibles y se elegirá **la que dé menor error de Frobenius al
control** (es decir, la que *más favorece* al control), decidido antes de
cualquier medida de perplejidad y anotado en el apéndice:

* (A) superbloques de 256 sobre el tensor aplanado, que cruzan fronteras de fila;
* (B) superbloques alineados a la fila (224 = 7·32 para los de sub 32; 256 no
  cabe), que no cruzan filas pero cambian ligeramente el coste en bits.

Si se elige (B) se recalculan y se publican los bytes de esos brazos.

---

## 4. Potencia y número de ventanas — se fija **antes** y no se toca

Regla, fijada ahora:

1. Se mide un **par piloto en la partición `dev`** (nunca en `test`):
   control bf16, códec b=5 y `kq-igual-bytes b=5`, con las 128 ventanas de
   `dev` ya congeladas en `scratchpad/banco/ventanas/dev_n128_L256.npz`.
2. De ese piloto se toma `σ_d` de los tres contrastes
   {códec b5 vs control, kq-eq b5 vs control, códec b5 vs kq-eq b5}.
3. `N` = el **máximo** sobre esos tres de `n_necesario` que devuelve
   `banco potencia` con `--umbral 0.01 --alfa 0.05 --contrastes 23
   --potencia 0.80` en el escenario `candidato_identico_al_control` (que, según
   el README del banco, es también el `n` necesario para **detectar** un efecto
   del 1 % como distinto de cero), redondeado hacia arriba a la siguiente
   potencia de dos.
4. **Topes**: `N ≤ 1024` por presupuesto de cómputo (la partición rinde
   294 850 tokens, es decir 1147 ventanas de L = 256 como máximo, así que 1024
   es también casi el tope físico) y `N ≥ 128`. Si la regla pidiera más de
   1024, se fija `N = 1024` y se declara **explícitamente qué contrastes no son
   resolubles al 1 %**, sin informar ganador en ellos.
5. `N` se congela con `banco congelar` sobre `test` con `offset 0`, `L = 256`,
   y **ese archivo es el único** que se usa. El banco aborta si dos ejecuciones
   no comparten la huella SHA-256 de tokens.

**Regla de parada:** `N` queda fijado en el paso 3 antes de evaluar nada en
`test`. No se añaden ventanas después. No se mira ningún resultado intermedio
de `test` para decidir si seguir. No se elige la mejor configuración de un
brazo y se informa después sobre los mismos datos: cada brazo tiene **una sola**
configuración, la de la tabla de §3, decidida aquí.

**Determinismo:** antes de dar ninguna cifra se ejecuta el control dos veces
(`control_r1`, `control_r2`) y se exige `d_i = 0` exactamente para todas las
ventanas. Si no lo es, se para y se informa de que la tubería no es determinista.

---

## 5. Los 23 contrastes declarados (Bonferroni)

α de familia 0,05 → α por contraste = 0,05/23 = 0,002174.

Contra el control (15 brazos cuantizados, brazo 5 es el control):

1. códec b=5 vs control
2. Q5_K vs control
3. Q6_K vs control
4. int4 g128 vs control
5. códec b=4 vs control
6. Q4_K vs control
7. códec b=3 vs control
8. Q3_K vs control
9. códec b=2 vs control
10. Q2_K vs control
11. kq-eq b=5 vs control
12. kq-eq b=4 vs control
13. kq-eq b=3 vs control
14. kq-eq b=2 vs control

Cara a cara (el códec como candidato, el k-quant como «control» del contraste):

15. **códec b=5 vs kq-eq b=5** — bytes idénticos. *Contraste primario de H1.*
16. códec b=5 vs Q5_K — el códec gasta 6,8 % menos bytes.
17. códec b=4 vs kq-eq b=4 — bytes idénticos. *Contraste primario de H2.*
18. códec b=4 vs Q4_K
19. códec b=4 vs int4 g128
20. códec b=3 vs kq-eq b=3 — bytes idénticos. *Entra en H3.*
21. códec b=3 vs Q3_K
22. códec b=2 vs kq-eq b=2 — bytes idénticos.
23. códec b=2 vs Q2_K

Diferencia de diferencias para H3 (se calcula sobre los mismos datos y **se
cuenta dentro del mismo α de familia**, reutilizando el contraste 20 y el 15 sin
añadir uno nuevo; si se juzgara que es un contraste adicional, α pasaría a
0,05/24 = 0,002083, lo que no cambia ninguna conclusión al nivel de precisión
que se espera, y se informará el resultado con las dos α):

    DiD_i = [NLL(kq-eq b3)_i − NLL(códec b3)_i] − [NLL(kq-eq b5)_i − NLL(códec b5)_i]

con intervalo por bootstrap de bloques sobre `DiD_i`, usando las mismas rutinas
de `banco/stats.py`.

---

## 6. Qué falsaría cada hipótesis — con números, antes de medir

Notación: `m` = media emparejada de `log PPL(k-quant) − log PPL(códec)` sobre las
ventanas, en el contraste cara a cara correspondiente. `m > 0` significa que el
códec va mejor. `IC` = intervalo del 95 % corregido por Bonferroni (M = 23),
cota más conservadora de las cuatro.

### H1 (bytes iguales, 5,125 b: contraste 15)

* **Confirmada** si `IC_inferior(m) > 0`, es decir, la cota inferior del
  intervalo deja al códec estrictamente mejor que `kq-eq b=5`.
* **Falsada** si `IC_superior(m) < 0`: el códec es estrictamente peor a bytes
  idénticos. Un solo resultado así contra el control a bytes idénticos basta
  para contestar «no» a H1.
* **No resuelta** si el intervalo contiene 0. En ese caso se informa el tamaño
  del efecto no resoluble y **no se declara ganador**.
* Contra `Q5_K` (contraste 16), que gasta **6,8 % más bytes**: si `m > 0` con
  `IC_inferior > 0`, el códec gana *además* gastando menos; si `m < 0` el códec
  pierde pero con menos bytes, y entonces **la conclusión debe salir de la curva
  interpolada**, no de la comparación directa.
* Umbral de relevancia declarado: una ventaja menor del **0,5 % de perplejidad**
  no se considera comercialmente relevante aunque sea estadísticamente
  significativa, y se dirá así.

### H2 (4,125–4,5 b: contrastes 17, 18, 19)

* **Confirmada** si `IC_inferior(m) > 0` **a la vez** frente a `kq-eq b=4`
  (bytes idénticos) y frente a `int4 g128` (que gasta 0,76 % más bytes).
* **Parcialmente confirmada** si gana a uno y no al otro; se dirá a cuál.
* **Falsada** si `IC_superior(m) < 0` frente a `kq-eq b=4`.

### H3 (la ventaja crece al bajar la tasa)

Con `m_b` = margen cara a cara contra `kq-eq b` a bytes idénticos:

* **Confirmada** si `m_3 > m_5` y el intervalo de `DiD` excluye el 0 por arriba.
* **Falsada** si `m_5 ≥ m_3` con el intervalo de `DiD` excluyendo el 0 por
  abajo — es decir, si la ventaja **se encoge** al bajar la tasa.
* **No resuelta** si el intervalo de `DiD` contiene el 0.
* Lectura adicional, no sustitutiva: la pendiente de la curva
  `log PPL` frente a `bits/peso` de cada familia. H3 implica que la curva del
  códec es **menos inclinada** que la de los k-quants. Si las dos pendientes
  coinciden dentro del intervalo, H3 queda como «ventaja constante en bits
  ahorrados», que es un resultado distinto y menos ambicioso.

### Falsación del proyecto entero

Se declarará «**es un flag que ya existe**» si se cumple **cualquiera** de:

* el códec a 5,125 b es peor que `kq-eq b=5` **y** peor que `Q5_K` con
  intervalos que excluyen el 0; o
* el margen del códec frente a `kq-eq` a bytes idénticos es menor del 0,5 % de
  perplejidad en **todos** los regímenes medidos; o
* la equivalencia en bits ahorrados frente a los `Qx_K` reales es menor de
  **0,25 bits/peso** en todos los regímenes (por debajo de eso, el salto entre
  tipos de llama.cpp ya cubre la diferencia).

Se declarará «**hay producto, al menos en este tensor y este modelo**» si el
códec gana a bytes idénticos con intervalo que excluye el 0 **y** el ahorro
interpolado frente a la curva `Qx_K` real es ≥ 0,25 bits/peso en el régimen de
3 bits.

---

## 7. Lo que este experimento no puede decidir, dicho ahora

* No separa el efecto sobre la tabla de entrada del efecto sobre la cabeza de
  salida: en este modelo son el mismo tensor (§0).
* No mide el 7B. No mide ningún modelo con `lm_head` separado.
* No mide velocidad, memoria al servir ni energía, y no prueba que un payload
  comprimido se pueda recargar y reproducir estos números (prueba de recarga
  equivalente: sigue faltando).
* No cuenta el código del descodificador del códec, que el control no necesita.
* No corrige los grados de libertad de la selección histórica de variantes
  hecha antes de este preregistro.
* `Q6_K`, `Q3_K`, `Q2_K` son reimplementaciones no verificadas contra
  `ggml-quants.c`.

---

## Apéndice (se rellena durante la ejecución, sin tocar lo de arriba)

* A1. Verificación del códec en `b = 5`.
* A2. Geometría elegida para los k-quants según la regla de §3.
* A3. `σ_d` del piloto y `N` resultante.
* A4. Determinismo del control.

---

# Apéndice — rellenado durante la ejecución

## A1. Verificación del códec en `b = 5` (y en 2, 3, 4)

`codec.cpp` recompilado aquí con `clang++ -std=c++17 -O3 -shared -fPIC`.
Comparación entre la reconstrucción `y` que devuelve el codificador en C y la que
produce el decodificador independiente de `wl.py` (`my_decode`, float64) a partir
**solo de los bytes empaquetados**, sobre los primeros 1 048 576 pesos del tensor:

| b | B/grupo | bits/peso | máx. \|dif\| cod. vs dec. independiente | err. rel. Frobenius en el corte |
|---|---|---|---|---|
| 2 | 34 | 2,125 | 9,51 · 10⁻⁹ | 0,295697 |
| 3 | 50 | 3,125 | 1,09 · 10⁻⁸ | 0,152301 |
| 4 | 66 | 4,125 | 1,12 · 10⁻⁸ | 0,077653 |
| **5** | **82** | **5,125** | **8,52 · 10⁻⁹** | **0,039531** |

**Resultado:** el criterio literal del preregistro era «error máximo 0» y **no se
cumple**: hay diferencias de ~10⁻⁸. La causa está identificada y no es un defecto:
el codificador en C hace la transformada de Hadamard inversa en **float32** y el
decodificador independiente en **float64**; 10⁻⁸ frente a un RMS de peso de
~1,45 · 10⁻² son ~7 · 10⁻⁷ en relativo, es decir el epsilon de float32. Los
**códigos** son idénticos (el decodificador los reconstruye desde los bytes y
llega al mismo nivel del libro). Se da por **verificado** el formato en `b = 5`
y se mantiene el brazo, declarando aquí el incumplimiento del criterio literal.

## A2. Geometría de los k-quants — y desviación declarada del preregistro

Error relativo de Frobenius sobre el **tensor completo** (136 134 656 pesos):

| tipo | superbloque 256 aplanado | bits/peso | superbloque 224 alineado a fila | bits/peso |
|---|---|---|---|---|
| Q2_K | **0,289510** | 2,6250 | 0,289269 | 2,6429 |
| Q3_K | **0,155928** | 3,4375 | 0,155903 | 3,4464 |
| Q4_K | **0,073081** | 4,5000 | 0,073018 | 4,5179 |
| Q5_K | **0,036569** | 5,5000 | 0,036490 | 5,5179 |
| Q6_K | **0,018184** | 6,5625 | 0,018175 | 6,5714 |

La regla preregistrada decía «elegir la de menor error de Frobenius», que sería
en los cinco casos la alineada a fila. **Se desvía de esa regla y se usa el
superbloque 256 aplanado**, por dos razones que se declaran aquí:

1. la variante alineada a fila gana ≤ 0,22 % en error relativo pero **cuesta
   0,2–0,7 % más bits**, así que no es inequívocamente «más favorable al
   control»: mejora el error y empeora la tasa a la vez;
2. el superbloque 256 es la geometría **real** de Q5_K/Q4_K/Q3_K/Q2_K/Q6_K en
   llama.cpp; llamar «Q5_K» a una variante de 5,5179 bits sería inexacto.

La desviación es inmaterial: la diferencia entre las dos geometrías es de la
cuarta cifra decimal, mientras que las diferencias que decide el experimento son
de la segunda. Se publican ambas columnas para que cualquiera pueda rehacer el
análisis con la otra elección.

Se confirma también, sobre el modelo real, lo anunciado en §0: `ne[0] = 896` no
es múltiplo de 256, así que ninguna de estas cinco variantes es aplicable por
llama.cpp a este tensor tal cual.

## A3. Piloto en `dev`, σ_d y número de ventanas

Piloto sobre las 128 ventanas congeladas de `dev`
(`sha256_tokens` heredado de `scratchpad/banco/ventanas/dev_n128_L256.npz`).
El control reprodujo **exactamente** la perplejidad que el banco original había
medido para bf16 en `dev` (19,498792621487926), lo que valida que esta copia del
banco no ha cambiado nada.

| | PPL (dev, n=128) | degradación | σ_d | corr. ventana a ventana | factor de reducción por emparejar |
|---|---|---|---|---|---|
| control bf16 | 19,498793 | — | — | — | — |
| códec b=5 | 19,634650 | +0,697 % | 0,013029 | 0,999627 | 51,8 |
| kq-igual-bytes b=5 | 19,824721 | +1,672 % | 0,016657 | 0,999400 | 40,6 |
| códec b=5 vs kq-eq b=5 | — | 0,968 % a favor del códec | 0,018425 | 0,999267 | 36,7 |

`n` necesario para resolver el 1 % con α = 0,05/23 y potencia 0,80:
27, 43 y **53** respectivamente; corregido por autocorrelación: 46, 72 y **117**.

La regla de §4 daría `N` = siguiente potencia de dos sobre 53 = 64, elevado al
suelo declarado de 128 → **N = 128**.

**Desviación declarada, al alza, decidida antes de medir nada en `test`:
`N = 512`.** Razón: los tres contrastes del piloto son los del régimen de 5 bits
y **no** son los que limitan la potencia de H3 (la diferencia de diferencias
entre regímenes, cuya σ es necesariamente mayor que la de cada margen por
separado) ni la de los brazos de 2 y 3 bits. 512 está dentro del tope
preregistrado de 1024 y del límite físico de la partición (1147 ventanas de
L = 256). Subir `N` solo estrecha los intervalos: no introduce ningún grado de
libertad que pueda fabricar un resultado, y la decisión se toma **sin haber
visto ni una cifra de `test`**. El número queda fijado aquí y no se toca
después; no se añaden ventanas una vez empezado.

Conjunto congelado que se usará, y el único:

    ventanas/test_n512_L256.npz
    sha256_tokens = 8008734be4436200f70bf322abcc98b3d61fab22d3a5fbf74fb13138e5ac709e
    512 ventanas x 256 predicciones = 131 072 predicciones
