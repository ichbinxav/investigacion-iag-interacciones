# Auditoría 48 — `agentes/` (conv_*, contradicciones, leyes_nuevas, maquinas_estados, antecedentes_*, ESTADO_*)

23-12-2026. Solo lectura sobre lo auditado; lo mío está todo en esta carpeta. No he ejecutado nada que
salga a la red ni he abierto `phi_core/universos`.

## Veredicto

**La parte con datos aguanta; la parte con conversaciones ya no se puede comprobar.**
Recontando desde los archivos brutos, **todas** las cifras de cabecera de `maquinas_estados`,
`leyes_nuevas` y `antecedentes_teoremas` salen exactas, al último dígito, y los dos informes que
podían haber adornado (el de máquinas de estados pierde contra el rival; el de leyes se declara ciego
fuera de su catálogo) dicen que pierden. No he encontrado ningún fallo grave.
Lo flojo es la trazabilidad: tres `INFORME.md` ya no coinciden con su propia huella, el fichero de
revisiones no se puede comprobar, la «copia previa» del documento auditado no es la versión auditada, y
la fuente de los ocho informes de conversaciones (`codex_breve/`) **ha desaparecido del equipo**.

## Lo que he recalculado (ejecutado, no leído)

| Qué | Resultado |
|---|---|
| `maquinas_estados`: 13 métodos × 1.000 autómatas desde `resultados/final_*.jsonl` | Exacto: compacto 361.903, TTT+Wp 331.931, H+ 329.632, anterior 1.298.121, **0 errores**; cociente 1,0903 [1,0582; 1,1222]; 160 gana / 25 empata / 815 pierde; salida 0,968; cpu 40 s contra 73 s |
| Robustez de ese intervalo | Sin estratificar por familia sale igual [1,0581; 1,1223]; pierde en las 5 semillas (1,05 a 1,13). La conclusión no depende del remuestreo elegido |
| `leyes_nuevas`: 3.240 mundos desde `examen/e_*.jsonl` | Exacto: 0 duplicados, 0/810 falsas alarmas, 96,4 % de «oculta», acierto 0,7818 frente a 0,7896, evidencia máxima en nulos −11,48, trampas 0/270, rivales 154/85/82 |
| Tamaño del catálogo | NB = 20+50+1 = 71 bases, NL = 355 leyes: la corrección «antes ponía 405» es correcta |
| `antecedentes_teoremas`: `redondeo_general.py todo 4` y `todo 5` | Reproducido: 180 clases, 221.907 demandas, **0 fallos** (19 s) |
| `antecedentes_teoremas`: `traduccion_y_f0.py` | Reproducido: 40.242 casos de traducción; 28 conjuntos de 3 bits que cuestan m sin estrella, con el mismo ejemplo |
| `contradicciones`: las 75 citas de `casos.csv` contra el documento | 74/75 están literalmente en su línea en `AUDITORIA_antes_de_corregir.md` |
| Huecos de los ESTADO declarados por `conv_ciencia` | Ciertos: DERMAL RESET, MFAP5, WIF1, GRID GHOST, HOT LABS, Synapse y World-to-Scent no aparecen en `ESTADO_cambra/olfucktory/resto` ni en `HUECOS_CODEX` |

También revisé a mano dos demostraciones y las doy por buenas:
- La de `redondeo_general.py` (basta comprobar k ≤ m−1) es correcta: el punto entero u = Σv_i − z es
  combinación convexa de los m+1 vértices afínmente independientes, y si es vértice de P tiene que ser
  extremo del símplex, luego uno de los v_i, lo que contradice que todos los l_i < 1.
- Además, el error numérico de `caras()` (reconstruir facetas con `limit_denominator(60)`) solo puede
  fallar en la dirección segura: una faceta ausente o más débil baja la cota c y produciría **falsos
  fallos**, nunca un «0 fallos» falso, porque la aserción `(V@a).max()<=b` impide una desigualdad no
  válida. El «0 fallos» es fiable.
- El certificado de `leyes_nuevas` también es correcto por inspección: N(y) = mínimo −log de
  verosimilitud sobre leyes y **cualquier** ruido iid es ≤ −log p(y) por Gibbs, y las longitudes L(y)
  pagan clase, ley y parámetros con códigos fijos, así que cumplen Kraft.

## Fallos, por gravedad

**Graves:** ninguno.

**Medios**

1. **La fuente de los ocho informes de conversaciones ya no existe.** `ESTADO_CONVERSACIONES.md` cita
   `/private/tmp/claude-501/s/042050857586/scratchpad/codex_breve/`, que hoy no está (`ls` → *No such
   file or directory*). Las ocho carpetas `conv_*/` contienen **solo `INFORME.md`**: ni huellas, ni
   `SHA256SUMS`, ni un extracto citado. Hoy no se puede comprobar ni una sola cita de las que sostienen
   todas las «decisiones del usuario con fecha». No es que estén mal: es que no son verificables, y el
   resto del lote sí lo es.
2. **Tres `INFORME.md` de mi lote ya no coinciden con su propia huella**, y `agentes/REVISIONES.sha256`
   no se puede comprobar: sus 8 líneas llevan un comentario al final y `shasum -c` las rechaza todas.
   Mismatches: `leyes_nuevas` (dice 023a1635…, es 9bdd4d1f…), `contradicciones` (822e5785… / 904d7351…)
   y `antecedentes_codec` (a6c54dff… / 4bb29c3e…). En los dos últimos hay recuadro «Corregido tras la
   revisión» que lo explica; **en `leyes_nuevas` no hay ningún aviso** de que el informe se editó
   después de firmarlo (el cambio visible es 405 → 355 leyes). `maquinas_estados` (82/82) y
   `antecedentes_teoremas` (7/7) cuadran enteros.
3. **La «copia previa» de `contradicciones` no es la versión auditada.** El informe y `CRITERIO.md`
   fijan 3.144 líneas y SHA `ec36dee3…`; `AUDITORIA_antes_de_corregir.md` tiene **3.193 líneas** y SHA
   `c9d97afb…`. La versión que se auditó no está guardada en ninguna parte. Consecuencia medida: una de
   las 75 citas, «Nada frente a EXL3.» (caso de la línea 3127), **no existe literal en ninguna versión
   guardada** — en la copia previa esa zona ya dice «Frente a EXL3 no ganamos: sección 71.». `lista.py`
   prometía abortar si una cita no estaba en su línea, y lo comprobaba contra el documento vivo, que
   entretanto cambió.
4. **`leyes_nuevas`: el control principal compara longitudes de distinta métrica.** En `metodos.py`,
   `mdl_ampliado` elige con `a = m if m['Lc'] < amp['L'] else amp`: `Lc` es la longitud estricta (rejilla
   de parámetros, con Kraft) de las clases ajenas y `amp['L']` es una longitud tipo BIC del catálogo.
   La frase más citada del informe —«el certificado no mejoró lo medido»— se apoya en ese control
   mixto. El sesgo va en dirección conservadora (Lc ≥ L, así que el control avisa menos de lo que
   avisaría con la misma métrica), pero no es una comparación homogénea y no se declara.
5. **Un defecto que el propio informe declara no se puede arreglar sin repetir el examen.** El punto 7
   («catálogo incluye “no hay ley” y el registro no separa las dos respuestas») no es recuperable desde
   `examen/e_*.jsonl`: ahí solo se guarda `modelo` = clase, y la clase `catalogo` cubre las dos. Lo
   comprobé: en los 270 mundos `sinley` el único valor es `catalogo`.

**Leves**

6. La garantía de Kraft solo se comprobó por fuerza bruta con n = 4 y tres matrices X (máximo 9,6e−05).
   Está declarado. n = 5 son 3.125 secuencias por X con EM en cada una: no cabe en mi presupuesto de 40 s
   por orden, así que lo dejo medido como pendiente, no hecho.
7. `antecedentes_codec` toma la distancia de partida (0,969 y 1,007 → 1,11 y 1,15 a igual tamaño) del
   conjunto de examen. Verificado en `exl3_05B/resultados/analisis.txt`, y es lo correcto: `PROTOCOLO.md`
   designa los 193 artículos de Wikipedia como medida principal y las 90 noticias como descriptivas.
   Pero en ese segundo conjunto, ya medido, sale 1,016 a 3 bits (→ 1,16 a igual tamaño) y el informe no
   lo menciona. El factor 3,91 por bit también se confirma (en noticias es 4,05).
8. `ESTADO_CONVERSACIONES.md` conserva las lecciones de método de `conv_ciencia` (comparador tonto
   0,78 vs 0,75, controles para fracasar, fugas) pero **pierde los veredictos con cifra**: TASKCODEC
   15,68 % frente al 20 % exigido, HEATPUMP macro-F1 0,171 frente a 0,339, RECALL 39/41 frente a 38/41,
   dos vectores duplicados entre entrenamiento y validación. Esos nombres solo aparecen en la lista de
   «proyectos que no están en ningún ESTADO» (línea 208). Es el mismo defecto que `contradicciones`
   reprocha al informe grande: la conclusión desfavorable existe, pero no donde se lee.
9. `ESTADO_CONVERSACIONES.md` §5 repite dos viñetas sobre diciembre con contenidos distintos.

## Mejoras (medidas antes y después)

1. **`verifica_citas.py`** — vuelve a localizar las 75 citas en cualquier versión del documento en vez
   de confiar en el número de línea. **Antes:** contra el documento vivo (ya corregido por `aplicar.py`),
   solo **1 de 75** citas sigue en su línea. **Después:** **74 de 75** localizadas (73 movidas, con la
   línea nueva, y 1 en su sitio), y la única perdida sale nombrada.
   `nice -n 19 python -I -B verifica_citas.py '<RAIZ>'`
2. **`HUELLAS_HOY.sha256`** — huellas de los 10 archivos clave de mi lote en formato comprobable, con la
   lista de mismatches vivos. **Antes:** `shasum -a 256 -c agentes/REVISIONES.sha256` rechaza **las 8
   líneas** por formato y no comprueba nada. **Después:** `shasum -a 256 -c` desde `agentes/` da
   **10 OK de 10**.

No he conseguido una tercera mejora medible: lo que falta de verdad (rehacer el examen de leyes con
«no hay ley» separado, n = 5 en Kraft, rehacer el lote de autómatas) no cabe en un proceso de 40 s con
4 GB de disco, y tocar los archivos congelados está prohibido.

## Qué ayuda a construir PHI CORE y qué no

**Ayuda, y es directamente aplicable a `phi_core/nucleo.py`:**
- **El certificado de no hipercompresión.** Hoy `nucleo.py` decide `fiable` con una heurística
  (`x.mean() − 3·x.std()/√n > 0` y un umbral `3 + log(nº candidatos)`): no tiene cota. Sustituirla por
  «alarma solo si la ley ajena comprime ln(1/α) nats más que el mejor modelo nulo, con todos los
  parámetros en rejilla fija» convierte el criterio 3 del `CRITERIO.md` («sabe cuándo no sabe») en algo
  con α demostrado. Medido en `leyes_nuevas`: 0 falsas alarmas en 810 y evidencia máxima −11,48 nats
  frente a un umbral de 4,61 — muy conservador, que es el defecto a vigilar.
- **Familias trampa en el examen.** Lo más honrado de `leyes_nuevas` es medir su propia ceguera con
  mundos que **ningún** lenguaje puede escribir (suma de 4 variables, retardo de dos pasos): 0 de 270
  detectados. El `CRITERIO.md` de PHI CORE tiene familias aprendibles, de azar y de cambio, pero
  ninguna «fuera del lenguaje». Añadirla, y permitir la respuesta «algo falla y no sé qué», separada
  de «no lo sé».
- **`identidad.py`: comprobar si tu método ya es uno conocido.** Comparó palabra por palabra la lista de
  pruebas del certificado compacto con HSI de libro: 200 de 200 idénticas. PHI CORE debería correr esa
  prueba contra cada lenguaje antes de llamar «general» a nada.
- **Rival de libro antes de la cifra propia, y el mismo contador para todos.** `PREREGISTRO.md` de
  `maquinas_estados` es el molde: define la unidad de coste (cada observación), prohíbe ventajas
  asimétricas y congela el rival antes del lote final. Encaja con el `CONTRATO.md` (cada llamada cuesta
  1 observación) y con «el rival a batir es el mejor de media en este mismo examen».
- **El listón barato obligatorio.** El `Ignorante` de `nucleo.py` es exactamente la lección del
  comparador tonto (0,78 contra 0,75): mantenerlo como listón en toda familia, también cuando gane.
- **Reserva que nadie ve al ajustar.** `_parte()` (uno de cada tres episodios) es la misma disciplina que
  `analiza()`; conviene además registrar el valor oculto acertado, como hace el informe de leyes
  (94–100 % de los pasos), para distinguir «acierta» de «entendió».

**No ayuda:** todo lo específico del códec y los bytes (escalas FP16, EXL3, GGUF, reparto de bits), el
inventario de contradicciones de un documento concreto, y el contenido de las conversaciones (precios,
cuentas, proyectos). De `conv_*` solo son transferibles las lecciones de método ya resumidas en el §4
de `ESTADO_CONVERSACIONES.md`; el resto es historia de negocio y no toca a PHI CORE.

## Lo que no he mirado

- `phi_core/universos` (prohibido) y OneDrive (fuera del encargo).
- No he reejecutado nada pesado: ni el examen de leyes (solo lo he recontado), ni el lote de 1.000
  autómatas, ni `identidad.py`, ni `pequenos.py`, ni los `c1`–`c6` de `contradicciones` (necesitan los
  datos de la campaña en `outputs/`).
- De `antecedentes_codec` solo he verificado las razones de KL en `exl3_05B/resultados/analisis.txt`;
  **no** he recalculado `matrices.jsonl`, `escalas.json`, los 5.591.040 → 612.096 bytes de escalas ni he
  tocado `motor.cpp` / `libmotor.so`.
- `maquinas_estados/original/` (el apéndice literal) lo he listado pero no leído.
- Los ocho informes `conv_*` y los cuatro `ESTADO_*`/`HUECOS` los he leído y cruzado entre sí, pero
  **no** contra las conversaciones originales: la fuente ya no está (ver fallo 1) y `~/.codex` está
  prohibido.
- No he abierto ningún archivo de claves, `.env` ni documento personal. No he visto ninguna credencial
  en lo que he leído; en `conv_ciencia/INFORME.md` hay referencias a un alta de cuenta y a datos de
  licencia dudosa, descritas sin valores, y así las dejo.
