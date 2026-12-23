# Codex, zona B: diciembre 11–31 (menos el 22) y todo lo que no lleva fecha

Lectura del 23 de diciembre de 2026. Zona asignada: las carpetas de `/Users/xavimartinezcontero/Documents/Codex`
con fecha a partir del 2026-12-11 (resultaron ser `2026-12-12`, `2026-12-14`, `2026-12-16` y la carpeta
`2026-12-22` ya leída por otro agente) y todo lo que cuelga de `Codex` **sin** fecha en el nombre:
`OLFUCKTORY_*`, `olfucktory-foundations-20261103`, `LMStudio-Workspace` y los archivos sueltos.

Todo lo de aquí se leyó en disco. No se modificó, movió, borró ni ejecutó nada de `Documents/Codex`:
las bases SQLite se abrieron en modo `immutable=1` y los ZIP se compararon por CRC sin extraerlos.
Las tres cifras que recalculé se marcan **demostrado**; las que el proyecto midió y dejó escritas con
su método, **medido**; las que solo aparecen afirmadas en un informe, **comunicado**.

---

## 1. Qué proyectos hay aquí

Solo dos, y uno de ellos es el mismo en dos fases:

| Proyecto | Dónde | Qué es |
|---|---|---|
| **OLFUCKTORY / ATLAS (Fragrantica)** | `2026-12-12`, `2026-12-14`, `2026-12-16/hol` | Recolección, deduplicación y empaquetado de un catálogo de perfumes y sus reseñas. Es el grueso del volumen: 40 de los 42 GB. |
| **OLFUCKTORY / GENESIS (ciencia)** | `OLFUCKTORY_*`, `olfucktory-foundations-20261103`, `RELEVO_*.txt`, `OLFUCKTORY_VISION_9_PILARES.txt` | La nariz y el cerebro virtuales: receptores, percepción, mezclas, biofísica. Informes y evaluaciones, casi todas negativas y honestamente escritas. |
| **LM Studio (puente)** | `LMStudio-Workspace` | Espacio de trabajo de un asistente local con los traspasos de GENESIS copiados dentro. No produce ciencia propia. |
| **CAMBRA** | dos PNG sueltos | Dos capturas de pantalla de un informe de costes de pago. Nada más. |

**No hay nada de WeightLab, Interacciones, AQUA ni TRACE en mi zona.** Lo comprobé con `grep` sobre todos
los `.md/.txt/.json/.csv` de la zona (excluyendo `node_modules`, `site-packages` y `.venv`): cero
coincidencias con `WeightLab`, `MATRIZ_INTERACCIONES`, `COGNITION_ZERO`, `exl3` o `cifar10h`.
Respecto a `AUDITORIA_WEIGHTLAB.md` y `MATRIZ_INTERACCIONES.csv` del espacio común: **esta zona no
aporta NUEVO, ni confirma YA ESTÁ, ni CONTRADICE nada**. Son proyectos disjuntos.

---

## 2. Inventario

Sin `node_modules`, `site-packages`, `.git`, `.venv` ni cachés.

- **24.382 archivos, 41,87 GB** en bruto.
- Quitando duplicados exactos por SHA-256: **20.248 archivos, 25,82 GB**. Es decir, **16 GB son copias byte a byte**.

| Carpeta | Archivos | GB | Duplicados exactos |
|---|---:|---:|---:|
| `2026-12-12/referenced-chatgpt-conversation-this-is-an/work` | 4.720 | 20,41 | 2.084 |
| `2026-12-12/referenced-chatgpt-conversation-this-is-an/outputs` | 128 | 13,31 | 82 |
| `2026-12-14/referenced-chatgpt-conversation-this-is-an/outputs` | 16.790 | 4,70 | 1.686 |
| `2026-12-14/referenced-chatgpt-conversation-this-is-an/work` | 838 | 2,17 | 111 |
| `2026-12-16/hol/work` | 216 | 0,230 | 66 |
| `2026-12-16/hol/outputs` | 156 | 0,176 | 85 |
| `2026-12-16/que` (work+outputs) | 10 | 0,003 | 0 |
| ZIP sueltos `OLFUCKTORY_*.zip` (14) | 14 | 0,153 | 0 |
| `OLFUCKTORY_AUDITORIA_DATOS_CICLO_01` | 98 | 0,292 | 3 |
| `OLFUCKTORY_BRAIN_NARIZ_CICLO02/03/04` | 196 | 0,106 | 0 |
| `OLFUCKTORY_MEGA_DATOS_20261104` | 168 | 0,081 | 0 |
| `olfucktory-foundations-20261103` | 1.018 | 0,158 | 17 |
| `LMStudio-Workspace` | 18 | 0,087 | 0 |
| Sueltos (2 PNG, 2 TXT) | 4 | 0,047 | 0 |

**Dónde está el peso muerto.** Los 13,3 GB de `2026-12-12/outputs` son diez ZIP maestros consecutivos
(`OLFUCKTORY_PERFUMES_LOTE29.zip` … `LOTE38.zip`, de 1,0 a 1,4 GB cada uno); cada uno contiene al
anterior más el incremento. Los 20,4 GB de `work` son los directorios de construcción de esos lotes,
más seis SQLite de respaldo de 300–570 MB. En `2026-12-14/outputs` hay 14.786 ficheros `.gz`: son las
capturas WARC y HTML crudas del servicio, una por página leída.

**Los 14 ZIP sueltos de `OLFUCKTORY_*` son redundantes.** Comparé entrada por entrada por CRC-32 contra
los archivos sueltos de las carpetas `OLFUCKTORY_*`: de las 338 entradas de los catorce ZIP, **solo 14
no existen ya como fichero suelto**, y trece de ellas son el `MANIFEST.json` propio del ZIP. Los cuatro
`.zip.sha256` que acompañan a algunos verifican correctamente. Son empaquetados de envío a Leonardo,
no contenido nuevo: unos 153 MB recuperables si alguna vez se quiere hacer sitio (la zona es de solo
lectura, aquí solo lo anoto).

**Carpetas vacías:** `2026-12-14/referenced-chatgpt-conversation-this-is-an-2/{outputs,work}` están vacías.

---

## 3. OLFUCKTORY / ATLAS — la recolección de Fragrantica

### 3.1 Qué es y de dónde viene

Un catálogo de perfumes de Fragrantica y NoseTime con sus reseñas, construido por lotes numerados.
La unidad de recuento es **el par «identificador de perfume + huella SHA-256 del texto normalizado»**
(NFKC, minúsculas, espacios unificados). Los propios documentos insisten, con razón, en que un par
no es una reseña de una persona: puede ser la traducción de un mismo comentario en otra edición, o
una versión editada. El `LEEME.md` del ATLAS lo dice así: «El recuento de textos no equivale a
personas ni votos.»

Ruta del catálogo leído:
`/Users/xavimartinezcontero/Documents/Codex/2026-12-12/referenced-chatgpt-conversation-this-is-an/work/finalization37/candidate/ATLAS/`

### 3.2 La cadena de cifras, recalculada

| Cifra | Valor | Estado |
|---|---:|---|
| Pares al cierre del lote 28 (base) | 1.878.328 | comunicado |
| Suma de los nuevos de los lotes 29 a 37 | 218.568 | **demostrado** (recalculé la suma del historial de `FRAGRANTICA_PENDIENTES_TRAS_LOTE35.json` + lotes 36 y 37: 84.609+91.790+151+38.289+60+753+54+288+2.574) |
| Total tras el lote 37 | 2.096.896 | **demostrado** (1.878.328 + 218.568) |
| Total tras el lote 38 (maestro congelado) | 2.096.902 | comunicado (+6 pares) |
| Incremento acumulado del servicio local | 74.730 | **demostrado** (conté las líneas de `opiniones_nuevas.jsonl.gz` del último snapshot: exactamente 74.730, y su SHA-256 coincide con el manifiesto) |
| Total publicado el 16 dic a las 17:11 | 2.171.632 | **demostrado** (2.096.902 + 74.730) |
| Total vivo en SQLite al último escrito (16 dic, 20:30) | **2.180.228** | **demostrado** (tabla `known` leída en solo lectura) |

Las cifras cuadran. Lo que no cuadra con el relato optimista es **de dónde salen**: de los 74.730 pares
nuevos, **24.953 (un tercio) vienen de una importación de archivos públicos del 16 de diciembre**, no
de la recolección histórica. Y esa importación es la de procedencia más débil de todo el paquete, ver 3.5.

Reparto por edición del incremento publicado (`ESTADO_COMPROBADO_20261216.json`, medido): ruso 39.611,
inglés 33.320, portugués 794, polaco 399, español 398, rumano 113, griego 36, alemán 36, francés 20,
italiano 2, chino 1.

### 3.3 Cobertura real: el 62 % del catálogo sigue sin un solo texto

| Cifra | Valor | Estado |
|---|---:|---|
| Perfumes de Fragrantica en el catálogo | 145.787 | **demostrado** (tabla `products` del SQLite) |
| Perfumes **sin ningún texto local** | **90.120** | **demostrado** (misma tabla, `local_texts=0`) |
| Perfumes con texto | 55.667 | demostrado por diferencia |
| Capturas hechas | 7.074 | **demostrado** (tabla `captures`; la cola `queue` marca 7.074 `done`) |
| Capturas pendientes en la cola | **126.395** | **demostrado** (tabla `queue`, estado `pending`) |

El informe final del 16 de diciembre declara 5.038 capturas y 128.431 pendientes; eran las cifras de
su corte de las 16:41. A las 20:30 ya eran 7.074 y 126.395. No es contradicción: es que el proceso
siguió. Pero sí conviene saber que **ningún informe de la carpeta refleja el estado final**.

El escalón que importa: se han hecho 7.074 capturas y quedan 126.395. A eso hay que añadir lo que el
propio `OPTIMIZACION_AGRUPACION.txt` calcula: con 20 segundos entre peticiones, la cola entera son
**unas 376 horas** de descarga, antes de errores, análisis y consolidación. Y en 3.7 se ve que el
espacio libre no da.

### 3.4 El corte del 16 de diciembre, comprobado

El paquete `2026-12-16/hol/outputs/ATLAS_INCREMENTAL_20261216/` entrega un incremento de sesión.
Recalculé su contenido:

- `exportaciones/export_20261216T164154Z_ea30c372/pares_nuevos_sesion.jsonl.gz` tiene **886 líneas,
  886 pares (pid, body_hash) distintos, 28 perfumes distintos** (**demostrado**). Coincide exactamente
  con lo que declara `INFORME_FINAL.txt`: «886 pares nuevos, 28 perfumes con nuevos textos».
- Reparto por edición de esos 886: ruso 702, inglés 183, italiano 1 (**demostrado**).
- El rendimiento que declara —0,830244 pares nuevos por segundo— es, según su propio
  `INFORME_RENDIMIENTO.json`, el reloj de pared entre la primera y la última captura (1.067 s), con
  24 respuestas HTTP y 1,92 MB recibidos. El propio fichero lo etiqueta como «no benchmark».
  **Medido, y correctamente acotado por sus autores.**

Lo honesto de este paquete es que avisa de sus propios solapamientos: hay dos exportaciones del mismo
día (803 y 886 pares) que comparten inventario inicial y **no deben sumarse**; el `README_ES.txt` lo
dice dos veces.

### 3.5 Lo que no funcionó, que es casi todo lo que se intentó

Esta es la parte que merece leerse entera, porque el trabajo de los días 14 y 16 consistió
mayoritariamente en buscar corpus nuevos y **no encontrarlos**:

| Intento | Resultado | Fuente |
|---|---|---|
| Kaggle Wilson v4 (209.888 filas, 203.236 pares únicos) | **0 pares nuevos**; todos ya estaban. Comparación en 10,564 s con DuckDB | `FRAGRANTICA_KAGGLE_WILSON_V4_RESULTADO.json`, `BULK_RESULTADOS_COMPROBADOS.txt` |
| Revisión de 29 repos GitHub + 16 registros (14 dic) | ningún bloque nuevo de reseñas | `BULK_RESULTADOS_COMPROBADOS.txt` |
| 92 repositorios (ampliación tarde del 14) | **0 reseñas completas nuevas** verificadas | `BUSQUEDA_AMPLIADA_20261214.txt` |
| 57 repositorios más (ronda 3) | **0 nuevas**; el CSV de VILAS07 con 1.000 filas estaba entero ya presente | `BUSQUEDA_RESENAS_3_20261214.txt` |
| 7 archivos de repositorios, 14,49 MB (tarde del 14) | **0 reseñas nuevas** | `DESCARGA_REPOSITORIOS_20261214_TARDE.txt` |
| 25 repositorios más | «ningún corpus nuevo de reseñas utilizable» | `AMPLIACION_RESULTADOS_COMPROBADOS.txt` |
| Búsqueda de fuentes del 16 dic | **0 reseñas nuevas**; 4 archivos de metadatos CC BY 4.0 | `fuentes_nuevas/INFORME_FUENTES.txt` |
| Ronda 4 (14 dic) | 131 pares nuevos para 46 perfumes: 53 de Kiritosmiles, 5 de un apéndice académico, 73 de Lush revinculados | `BUSQUEDA_RESENAS_4_20261214.txt` |
| **Ronda 5 (16 dic)** | **24.953 reseñas importadas**, 46 perfumes | `BUSQUEDA_RESENAS_5_RESULTADO_20261216.json` |

**La ronda 5 merece una advertencia.** Es la única importación masiva que funcionó, y su propio
recibo declara (medido): `native_pid_present_in_source: false`. La identidad se estableció por
«coincidencia exacta y única de título + marca, más varios testigos literales exclusivos de reseña
completa, sin testigos contradictorios informativos». De 98.786 filas no vacías y 77.105 textos
únicos: 22.696 ya conocidos exactos, 54.269 candidatos antes de la revisión de identidad, 1.075
excluidos por calidad, **28.241 candidatos sin resolver conservados aparte**, y 24.953 importados.
También declara `perfumes_with_under_50_prior_reviews: 0`: es decir, **esos 24.953 textos no fueron
a los perfumes que les faltaban reseñas**, sino a 46 perfumes que ya estaban bien cubiertos. No
mejora la cobertura; engorda el total. Y lleva `commercial_reuse_authorized: false`.

Otros bloqueos documentados, todos con su evidencia:

- **Las 21 ediciones directas de Fragrantica llevan en pausa desde el 13 de diciembre** por respuestas
  403 y 429 (`status.json` lista 22 pausas con su host y su hora; la primera, `fragrantica.nl`, el 13
  a las 00:20). Toda la adquisición posterior es de Common Crawl, no de la web viva.
- El índice reciente de Common Crawl (CC-MAIN-2026-47) devolvió **HTTP 504** repetidas veces; los dos
  bloques de índice que sí se descargaron para `fragrantica.com` y `fragrantica.es` contenían
  **diez registros de robots.txt y cero fichas de perfume**.
- El corpus de Nottingham (2.112.790 reseñas, 104.894 perfumes, según el artículo IJPDS) **no tiene
  descarga pública ni licencia del dataset**. Es una cifra de terceros, no un activo.
- FragDB completo es de pago y no se compró; la muestra gratuita ya estaba incorporada.
- Un dato de calidad que casi se cuela: cinco categorías de votos del HTML traían **conteos
  negativos** (cuatro de longevidad, una de estela). Se conservan pero se excluyen de los válidos.

### 3.6 Lo que sí aportó, que son metadatos y no reseñas

- **Recuperación local de metadatos** (16 dic, medido): releyendo HTML ya descargado, el analizador
  conservó 45.310 referencias de notas, 37.907 de pirámide, 26.447 acordes, 3.530 agregados de
  valoración, 25.101 categorías de longevidad y 20.083 de estela que antes se perdían. 5.021 capturas
  de 3.838 perfumes. No es descarga nueva: es dejar de tirar lo que ya se tenía.
- **mmattyV/fragrance-scrape** (14 dic): 103.033 fichas, 84.447.703 bytes; **486 campos nuevos para
  312 perfumes**, de ellos 39 de notas y 34 de perfumistas. 304 campos de notas dudosos en cuarentena.
  Sin reseñas. Uso personal/educativo declarado.
- **10 CSV públicos, 51,29 MB** (14 dic): 127.273 filas validadas, 79.051 perfumes distintos, y de
  todo eso **393 campos sobre huecos del catálogo en 378 perfumes**. La proporción lo dice todo.
- **Scento / MrBob23 / 10ML** (16 dic): 1.479 fichas y 160 casas Scento, 761 distribuciones históricas
  en 254 perfumes, 89 relaciones de propiedad de marcas. CC BY 4.0 declarada. 420 materiales Scento
  descartados por estar ya presentes. **OdorNet quedó en cuarentena por errores de OCR: cero notas nuevas.**

### 3.7 El servicio local: estado real a 23 de diciembre

El servicio vive en
`/Users/xavimartinezcontero/Documents/Codex/2026-12-14/referenced-chatgpt-conversation-this-is-an/outputs/OLFUCKTORY_Fragrantica_Service`
y está **registrado como LaunchAgent de macOS**: `~/Library/LaunchAgents/com.olfucktory.fragrantica.local.plist`.

- **Ahora mismo no hay ningún proceso suyo vivo** (lo comprobé con `pgrep`; no paré nada). El último
  evento de `logs/events.jsonl` es del **16 de diciembre a las 19:30 UTC** y los ficheros se tocaron
  por última vez a las 20:30. Lleva seis días parado.
- `status.json` quedó con `stop_requested: true` pero el lote `local39-20261214T141717Z-09ab9d` sigue
  marcado `running` en la base: un cierre a medias, no un cierre ordenado.
- Ese lote está en **modo continuo**: `captures`, `seconds`, `network_requests` y `max_download_bytes`
  son todos `null` en su `limits_json`. Consumido hasta ahora: 3.158 peticiones, 7.800 intentos,
  231 MB descargados, 83.325 pares (**demostrado**, tabla `batches`).
- Hay **211 snapshots** en `snapshots/` y `state.sqlite` ocupa **723 MB**, más dos respaldos de 570 y
  425 MB en `backups/`.
- **El disco tiene 682 MiB libres.** El propio `MODO_CONTINUO_COMPROBADO.txt` ya avisaba el 14 de
  diciembre, con 2,69 GB libres, de que «no cabe toda la cola actual en el espacio disponible» y que
  el proceso se detendría antes de agotar el disco. Hoy, con 682 MiB, el servicio **no puede
  consolidar nada**: su reserva configurada es de 1,5 GB más 256 MB de margen. Si alguien pulsa
  `CONTINUAR.command`, se negará a escribir. Esto es lo más urgente de toda mi zona.

### 3.8 El ATLAS como documentación

Aparte de los números, el catálogo está documentado con un cuidado poco habitual. Ejemplos de lo que
sus propios ficheros declaran como límite (todo esto es **comunicado**, pero es el tipo de aviso que
suele faltar):

- 207.771 fichas con nombre y 2.023.615 parejas ficha-texto en el corte 28 del `LEEME.md`.
- Archivo histórico de 84.144 fichas; 354.290 textos con ID único y 334 con varios.
- NoseTime histórico: 41.087 observaciones de cuatro archivos, 11.152 correspondencias conservadas
  **como hipótesis**, 7.715 códigos de imagen sin confirmar.
- Fragrantica histórico: 140.297 entradas de catálogo, 1.172.976 filas de pirámides, 28.309 de índice.
- 127 pares de fichas entre las dos webs propuestos con `verificado=False`, con criterio escrito
  (mismo año, marca y título normalizados, Jaccard de notas ≥ 0,35 o nota común con perfumista compartido).
- La parte de química: 298 perfiles de aceites esenciales y 3.909 porcentajes positivos; 48.825
  estructuras moleculares; 3.157 filas del glosario IFRA de 2019. Comprobé de paso el ejemplo de la
  bergamota de `ACEITES.md`: 34,6+34,3+12,7+6,6+5,6 = 93,8 %, y dice que el 6,2 % restante queda sin
  asignar (**demostrado**, aritmética correcta).
- El aviso que se repite en cada documento: una nota olfativa publicada **no acredita** que una
  molécula esté en la fórmula, y un porcentaje de un aceite **no se transfiere** a los perfumes que
  mencionan esa planta.

---

## 4. OLFUCKTORY / GENESIS — la ciencia

Aquí el volumen es pequeño (unos 700 MB) y el contenido es el valioso: cuatro ciclos de auditoría
(`OLFUCKTORY_AUDITORIA_DATOS_CICLO_01`, `CICLO02`, `CICLO03`, `CICLO04`), un relevo de 23 KB
(`RELEVO_CLAUDE_BRAIN_NARIZ_20261104.txt`) y la rama aislada `olfucktory-foundations-20261103` con
tres informes largos: `ESTADO.md` (58 KB), `VEREDICTOS.md` y `ARQUITECTURA_CEREBRO.md`.

### 4.1 El resultado central: la capa del receptor no funciona, y está medido cinco veces

`VEREDICTOS.md` lo presenta como lo que es, un resultado del proyecto y no cinco fracasos sueltos.
Todo **medido** por ellos, con bootstrap pareado y particiones por esqueleto o por receptor:

| Intento | Qué probó | Resultado |
|---|---|---|
| `pilots.py` (piloto G3) | pasar la percepción por los receptores | directo 0,416 · híbrido 0,359 · **indistinguible de su propio barajado** (−0,0101, IC95 [−0,0244, 0,0074]) |
| `nose.py` pan-receptor | secuencia del receptor, receptores no vistos | 0,7436 frente a **0,7728 del control de solo molécula**: gana el control |
| `nose_v2.py` | atención cruzada residuo–átomo, ESM-2 650M | el receptor aporta **−0,0126** [−0,0502, 0,0223]; empate con su barajado a la cuarta cifra |
| LORAX (ICLR 2026, externo) | misma familia de arquitectura, por sus autores | R² **0,060** en receptores no vistos, por debajo del 0,088 de ProSmith |
| `pocket_test.py` | 118 rasgos del bolsillo | 0,7557 frente a **0,7858 del control** |
| `brain_spiking.py` | bulbo y piriforme de picos | lee el receptor (+0,1322 sobre su barajado) y **aun así pierde contra su propia entrada** (0,281 → 0,132) |

La conclusión que sacan: «el cuello de botella es medir. La arquitectura no lo arregla y la
representación tampoco. Eso no se compra con GPU.» Y la refuerzan con una segunda vía independiente:
tres codificadores químicos preentrenados (MoLFormer-XL, ChemBERTa-77M, ChemBERTa-zinc) **no ganan a
las huellas de Morgan en ningún eje**, con todos los intervalos cruzando el cero.

### 4.2 CROWN: lo recalculé yo, y es correcto

Es la comprobación más cara que podía hacerse barata, porque los arrays de predicciones están
guardados. Cargué `heldout.npz` de los dos candidatos y recalculé el Brier macro por atributo:

| Modelo | Brier macro (menor es mejor) | Lo que declara el proyecto |
|---|---:|---|
| Control (media de entrenamiento) | **0,129207** | 0,129207 |
| Candidato 8 rasgos RDKit | **0,134035** | 0,134035 |
| Candidato MoLFormer 768 | **0,134967** | 0,134967 |

**Demostrado**: 190.014 filas, 16 atributos, cada observación exactamente una vez en test.
Las dos representaciones son **peores que no hacer nada**, y el proyecto no promovió ninguna.
Es exactamente lo que dice `REPRESENTATION_COMPARISON.json`, sin maquillaje.
Ruta: `/Users/xavimartinezcontero/Documents/Codex/OLFUCKTORY_AUDITORIA_DATOS_CICLO_01/crown_explicit_panel/`

### 4.3 El techo medido, que es lo que debería gobernar las prioridades

Dos paneles humanos independientes (Keller 2016 y CROWN, 54 moléculas y 22 ejes en común) coinciden
entre ellos **0,748 de AUC mediana**. El mapa del proyecto llega a **0,625**: captura el **47 % de la
señal alcanzable** (medido). Y el patrón manda:

| Eje | Modelo | Techo | Hueco |
|---|---:|---:|---:|
| fruta | 0,671 | 0,903 | **0,232** |
| dulce | 0,623 | 0,855 | **0,232** |
| cálido | 0,560 | 0,771 | 0,211 |
| comestible | 0,625 | 0,815 | 0,190 |
| flor | 0,646 | 0,826 | 0,180 |
| podrido | 0,638 | 0,608 | ya en el techo |
| almizcle | 0,704 | 0,665 | ya en el techo |

«Donde las personas más coinciden es donde más lejos estamos.» El aviso propio: los techos por eje
llevan intervalos anchos porque se apoyan en 54 moléculas, y el 0,748 incluye intensidad, agrado y
familiaridad, que `pom.train` excluye.

### 4.4 Los positivos, que son pocos y pequeños

Conviene listarlos porque existen y están medidos con el mismo rigor que los negativos:

- **Fase gas y detector «¿huele?»**: añadir la volatilidad medida sube el AUC de **0,925 a 0,940** en
  3.533 moléculas, diferencia pareada **+0,0155 [+0,008, +0,024]**, gana en el 100 % de los remuestreos.
  Lo llaman «el primer resultado positivo del proyecto».
- **Dosis**: con una fila por medida y el log de la dosis, sobre 32.742 medidas, AUC pasa de 0,710 a
  **0,731 [0,716–0,744]**. La dosis sola da 0,541, así que no es un artefacto.
- **Potencia dentro de un mismo ensayo**: `Luc|H3A` **+0,150 [+0,083, +0,225]** y `Luc|HEK`
  **+0,117 [+0,023, +0,265]** frente a una constante, con 215 receptores apartados. Mezclando los 42
  estudios, en cambio, **nada bate a una constante**.
- **OLF-FORGE** (buscar, no generar): ventaja mediana **+0,516 sobre el azar en 5 de 7 ejes**.
- **consOR**: el primer conjunto de prueba limpio, cuatro receptores consenso artificiales que ningún
  modelo pudo memorizar. Su nariz saca **+0,346, IC95 [−0,282, +0,791]**, a favor en el 89 %. Con 11
  ligandos, y ellos mismos lo dicen: «no es una demostración».
- **El bulbo de Migliore reproduce exacto**: 49 tiempos de espiga, diferencia máxima **0,00000 ms**.

### 4.5 Los errores que ellos mismos encontraron

Esta es, a mi juicio, la parte más valiosa del archivo, y la que debería conservarse por encima de
cualquier cifra:

- **El titular de `brain.py` era un artefacto.** Apilaba dos paneles con escalas distintas en una
  columna, y como la concentración de CROWN es nula, esa columna se convertía en un **indicador de
  qué panel era cada fila**, que los controles no recibían. Ese indicador solo correlaciona **−0,9535
  con «cálido»**. Corregido: cálido 0,9579 → **0,2606**, frío 0,9557 → **0,2334**, media 0,5550 →
  0,3718; las escalas que ganan pasan de «21 de 24» a **5 de 23**.
- **`brain_v2.py` tenía fuga total.** Las 73 moléculas de prueba estaban todas en entrenamiento.
  Con el criterio del proyecto sobreviven **6 moléculas** y el resultado «dejó de ser estimable».
- **MolOR**: el mapeo de su matriz estaba mal (AUC 0,929 con el orden correcto frente a 0,659 con el
  equivocado), y sus 1.237 receptores son en realidad **252 proteínas**, de las que **249 están en su
  entrenamiento**. Sus perfiles son «en un 87 % dos números».
- **Las etiquetas sintéticas de MolOR no aportan nada.** El error bajó de 1,198 a 1,005, lo que
  parecía un éxito; **el control placebo** (la misma fila con la etiqueta sustituida por la media del
  entrenamiento) da **1,007**. Ganancia real sobre su placebo: **+0,002 [−0,030, +0,035]**. Toda la
  mejora venía de regularizar.
- **Tres errores en el medidor de RMSD** que daban un número en vez de avisar; **dos errores en el
  arnés de acoplamiento**, uno de ellos acoplando contra la proteína equivocada (la subunidad G en
  lugar del receptor) en cuatro de siete complejos.
- Y el patrón que extraen: las seis afirmaciones falsas **aparecieron todas en la costura entre dos
  piezas** (dos numeraciones de residuo, dos paneles, dos vocabularios, dos niveles de derechos),
  ninguna dentro de un módulo. De ahí la regla: «cada junta lleva su control barajado».

### 4.6 Los ciclos 01–04: datos adquiridos, nada entrenado

El `RELEVO_CLAUDE_BRAIN_NARIZ_20261104.txt` es el documento que ordena los cuatro ciclos. Resumen de
lo adquirido y su estado real (todo **comunicado** salvo donde indico):

| Fuente | Qué es | Estado |
|---|---|---|
| **M2iOR** | 35.891 experimentos de insectos, 41 DOI, 28 especies, 763 estímulos, 338 receptores | CC BY 4.0, normalizado sin pérdida, sidecar transferido. **No entrenado** |
| M2OR contextual humano | 36.708 mediciones, 119 contextos, **35.016 grupos resueltos + 51 discordantes** | **Demostrado**: conté 35.067 líneas en `M2OR_HUMAN_CONTEXTUAL_FOLDS.jsonl.gz` |
| **recovered_neural** | Burton 186.744 + Nagappan 371.250 + DANDI 184.761 = 742.755 filas | Recuperadas de la biblioteca del Mac, **no son experimentos nuevos**. Job 63504633 PENDING |
| **OSMO / Lee 2023** | 14.842 ensayos, 8.498 resueltos, 228 moléculas, 55 descriptores | S2 **peor** (RMSE 0,9357 vs 0,8381); S3 mejora mínima (0,7263 vs 0,7284). No promovido |
| **Olender 2016** | Tabla S7: 849 genes × 4 muestras = 3.396 medidas | 1.623 valores de 0,003 son sustitución de ceros del autor, no expresión. Es RNA, **no activación por ligando** |
| **Memoria episódica (OSF m5236)** | 1.908 presentaciones, 106 personas, 1.692 endpoints nuevos | Ya existía en la biblioteca como `memorable_scents_osf`: **corrección de novedad explícita**. Reconocimiento Brier 0,1731 vs 0,1752; contexto 0,2519 vs **0,2503 (peor)** |
| **Liverpool 2026** | 40 participantes, 10.200 medidas | Baseline **peor**: RMSE 2,436 vs 2,432 |
| **Liverpool 3124 (ERP)** | 7.200 ensayos, 50 personas, 736 amplitudes | Conductual 2,585 vs 2,595; **todos los intervalos ERP incluyen cero**. 4.464 celdas con `#NAME?` recuperadas por identidad de imagen |
| **hORMdb** | 119.069 variantes | «No son 119.069 ensayos funcionales» |
| memory_poetry_2024, LikeWant | 87 niños / 36+35 participantes | LikeWant: licencia OSF nula, **entrenamiento no autorizado** |

El tono de todo el relevo es el correcto: «normalización, ingesta, entrenamiento, evaluación y
promoción son etapas distintas. Persisten tareas en todas ellas; objetivo global **NO completado**.»

### 4.7 Un detalle de coherencia que conviene conocer

Entre `olfucktory/ESTADO.md` (2 nov) y `LMStudio-Workspace/proyectos/genesis-handoff/Claude-HANDOFF_PAUSA_2026-11-03.md`
(3 nov) hay una discrepancia pequeña sobre el acoplamiento cruzado: el primero dice «el ligando nativo
gana su propio bolsillo **1 de 7** veces, y el azar es 1 de 7»; el segundo resume «cross-docking **2/7**
receptores correctos». La conclusión es la misma —vía cerrada— pero la cifra no coincide. Como el
handoff de LM Studio es un resumen de segunda mano que él mismo declara «no reproducido aquí», me
quedo con el 1 de 7 de `ESTADO.md`, que es donde está el fichero de resultados.

---

## 5. LM Studio y los sueltos

`LMStudio-Workspace` (87 MB, 18 archivos) contiene las instrucciones del asistente local, dos entradas
de «memoria» que son **literalmente la frase “PRUEBA AUTOMÁTICA DE MEMORIA LOCAL. Contenido sintético
sin datos personales.” repetida unas 500 veces** (una prueba de archivado, sin contenido), y la
carpeta `proyectos/genesis-handoff` con cuatro documentos copiados de GENESIS. El valioso de los
cuatro es `Repo-HANDOFF.md` (53 KB, 1 de noviembre): el traspaso completo del repositorio
`genesis-discovery`, con su inventario de 15 tablas, 24 fuentes de datos, los tres experimentos
cerrados (EGFR RMSE 0,83 frente a 1,39 de referencia; multidiana mediana 0,797 frente a 1,074, mejor
en el 96,2 % de 940 dianas; olores con sintéticos Pearson 0,3796 frente a 0,4515 del bosque aleatorio,
es decir el bosque simple gana) y una lista muy clara de lo que falta. Ese repositorio está **fuera**
de mi zona (`/Users/xavimartinezcontero/genesis-discovery`); aquí solo hay su documentación.

Los dos PNG sueltos (`cambra-report-verificado-demo*.png`) son capturas de un informe CAMBRA de costes
de pago: oportunidad anual 50.230 €, rango defendible 39.968–60.492 €, tasa efectiva 2,13 % frente a
objetivo 1,62 %, calidad de evidencia «Verificado». Es una **demo**, según su propio nombre de
archivo; no hay ningún dato ni código de CAMBRA en mi zona que lo respalde.

---

## 6. Material de terceros descargado (lo declaro, no lo analizo)

Hay bastante, y conviene que conste porque infla los recuentos de archivos:

- **Páginas HTML de terceros**: `pawel_index.html` (2,97 MB), `pawel_example.html` (1,65 MB),
  `fathom_v.html`, `terror_magnificence.html`, `novatv/index.html`, dos HTML de Notion, once fixtures
  HTML por idioma en `2026-12-16/hol/work/audit/metadata_candidate/fixtures/`.
- **Artículos y tesis**: `aldebagh_thesis.txt` (99 KB) con 18 páginas de apéndice extraídas,
  `copeland_thesis.pdf`, `dolmatova2026.pdf`.
- **Ficheros `robots.txt`** guardados como evidencia de política de acceso: al menos trece
  (Common Crawl, Hugging Face, Zenodo, OSF, DataCite, Figshare, OpenAIRE, Mendeley, De Gruyter,
  MathNet, Kentucky, GUPEA, archive).
- **CSV y datasets públicos** de Kaggle, Hugging Face y GitHub: `mmatty_fragrance_data.csv` (84 MB),
  ocho `olga_fra_perfumes*.csv`, `final_data.csv` (50 MB), `preprocessing_historical_dataset.csv` (19 MB),
  y los cinco CSV de reseñas de la ronda 4.
- **`2026-12-16/que/outputs/PCUP_BOOST_Reglamento_Noviembre_2026.pdf`** (320 KB): el reglamento en
  francés de la convocatoria BOOST 2026 del incubadora deeptech PC'UP de la ESPCI Paris–PSL, más ocho
  capturas de pantalla de sus páginas en `que/work`. **No tiene relación con OLFUCKTORY**: es una
  convocatoria de incubación descargada y verificada página a página. Es la única cosa de mi zona que
  no pertenece a ninguno de los dos proyectos.

Nada de esto lo he analizado por contenido científico propio.

---

## 7. Lo desfavorable, reunido

Para que no quede diluido entre los números buenos:

1. **El disco está en 682 MiB libres.** El servicio de Fragrantica necesita 1,75 GB reservados para
   consolidar. No puede trabajar y, si se reanuda, se negará a escribir. Y hay 16 GB de duplicados
   exactos y 153 MB de ZIP redundantes en esta misma zona.
2. **El servicio quedó a medias**: `stop_requested: true` con el lote marcado `running`, LaunchAgent
   instalado, 723 MB de SQLite y 211 snapshots. Seis días sin actividad.
3. **La adquisición directa está muerta desde el 13 de diciembre**: 21 ediciones en pausa por 403/429,
   más el índice reciente devolviendo 504. Todo lo posterior es archivo histórico de 2016–2017.
4. **62 % del catálogo sigue sin un solo texto** (90.120 de 145.787 perfumes), y las 126.395 capturas
   pendientes son unas 376 horas de descarga que no caben en el disco.
5. **Siete rondas de búsqueda de corpus nuevos dieron cero o casi cero.** La única que dio volumen
   (24.953) no tiene identificador nativo en la fuente, no mejoró la cobertura de los perfumes pobres
   y lleva `commercial_reuse_authorized: false`.
6. **En la parte científica, la mayoría de resultados son negativos**: cinco arquitecturas de
   receptor fallan, los codificadores preentrenados no ganan a Morgan, CROWN empeora con ambas
   representaciones (recalculado por mí), OSMO S2 empeora, Liverpool empeora, la memoria episódica
   asociativa empeora, el aprendizaje PU mejora 9 ejes y empeora 215 de 792, el aprendizaje activo
   rinde peor que el azar con 60 semillas, y de 17 ejes de la misión 22 solo 4 sobreviven FDR.
7. **Seis afirmaciones que el proyecto daba por buenas eran falsas** y se descubrieron solas; dos de
   ellas (el indicador de panel de `brain.py` y la fuga total de `brain_v2.py`) habrían sido titulares.
8. **La auditoría de las 50 misiones sigue sin entregarse**, prometida desde el 3 de noviembre.
9. **Derechos sin resolver en varios frentes**: M2OR v1.2.0 con licencia contradictoria (su web dice
   «All Rights Reserved», su GitHub Apache 2.0), OlfactionBase y las dos tablas de Sharma en
   cuarentena, DREAM 2025 expresamente prohibido, NEMO sin licencia en ningún sitio, LikeWant con
   licencia nula, tres conjuntos en nivel `owner_asserted_unverified`, y la contradicción entre
   `nose.py` y `provenance.py` sobre Leffingwell/Arctander/Dravnieks que el usuario pidió **no**
   revisar por iniciativa propia.
10. **Nada de la ciencia está entrenado ni promovido.** Los ciclos 01–04 son adquisición, normalización
    y evaluación de candidatos; el job 63504633 lleva PENDING desde el 4 de noviembre por
    `QOSMaxCpuPerUserLimit`.

---

## 8. Pendientes concretos que dejan los documentos

De Fragrantica:

1. Resolver el espacio en disco antes de tocar nada más. Es bloqueante.
2. Cerrar ordenadamente el lote `local39-20261214T141717Z-09ab9d` o decidir si se retoma; hoy está en
   un estado inconsistente.
3. Decidir qué hacer con los 28.241 candidatos de texto sin resolver de la ronda 5.
4. Revisar si los 24.953 importados merecen quedarse, dado que no mejoran cobertura y su identidad se
   infiere por título y marca.
5. Las 975 fichas parciales originales siguen sin prueba nueva de completitud desde el lote 28.

De la ciencia:

6. Reconsultar el job 63504633 y recoger logs, métricas y artefactos; **no relanzarlo**.
7. Reintentar `merge_candidate.py` de Liverpool cuando se libere el bloqueo del PID 36531;
   **no matar el proceso**.
8. Diagnosticar el fallo del job 63422783 (fase 3 de MD con membrana, falló en 3 segundos, nunca
   investigado).
9. Reentrenar MolOR apartando las seis subfamilias donde el control tonto flaquea (OR8D 0,438,
   OR2M 0,508, OR2W 0,536, OR52D 0,539, OR1M 0,546, OR5K 0,555). Son seis entrenamientos, no otra matriz.
10. **La palanca más barata según sus propios números**: Haag 2021 (CC BY, 2.848 pares, 389 genes OR
    humanos) publica los **negativos** del cribado completo. Es la única hipótesis barata que explica
    por qué cinco arquitecturas fallan.
11. Antagonismo: la biblioteca tiene **0 filas**. Entrarían unas 86 (ChEMBL 62 + Kanemaki 24).
12. Las **1.430.000 valoraciones individuales de Keller** (55 personas) están en disco sin ingerir.
13. Escribir a los autores de M2OR v1.2.0 (1.402 secuencias, 640 más que las nuestras) y de OR7A17.
14. Decidir sobre `var/pgdata` (fuera de mi zona, ~93 MB, posible base PostgreSQL real sin respaldo
    confirmado). Pendiente desde el 3 de noviembre.
15. Entregar la auditoría de las 50 misiones.

---

## 9. Qué no he leído, y por qué

- **Los diez ZIP maestros `OLFUCKTORY_PERFUMES_LOTE29–38.zip`** (13,3 GB) y los ZIP de ATLAS por lote:
  son el producto empaquetado, su contenido está descrito en los `LEEME`/`RESENAS` que sí leí entero,
  y abrirlos no cabe en 682 MiB.
- **Las seis bases SQLite grandes** (`state.sqlite` 723 MB, dos respaldos de 570 y 425 MB, tres copias
  de mantenimiento de ~420 MB, `seed-c12e4f…` 321 MB, `selection_snapshot_v2` 305 MB): de `state.sqlite`
  sí leí el esquema y los recuentos de todas las tablas en modo inmutable; de las demás, solo su
  tamaño y nombre. Son respaldos de la misma base en momentos distintos.
- **Los 14.786 ficheros `.gz` de `2026-12-14/outputs`**: son las capturas WARC y HTML crudas, una por
  página. Leí el formato y los recuentos agregados, no las páginas.
- **`FRAGRANTICA_INVENTARIO_LOTE30–37.jsonl.gz`** (42 MB cada uno, ocho de ellos) y los
  `CONSULTAS_PENDIENTES` (21–23 MB): inventarios de cola, redundantes entre sí.
- **El código**: unos 300 ficheros `.py` entre el servicio, los ciclos y la rama de fundaciones.
  Leí su propósito y los informes de sus resultados, no su implementación. De `supervisor.py` (61 KB),
  `historical_parser.py`, `bulk_compare.py` y los `train_*.py` sé qué hacen por sus informes y sus
  pruebas, no por lectura línea a línea.
- **Los trece documentos de `spec_v1.4.0`** (166 páginas, ~500 KB de Markdown): leí los cuatro
  documentos de resultados y verificación enteros (`RESULTS_AND_LIMITATIONS`, `VERIFICATION_REPORT`,
  `CHANGELOG`, `README`) y el índice completo de encabezados de los otros nueve. El cuerpo de
  `01_MASTER_SPEC` (82 KB), `05_REQUIREMENTS_TRACEABILITY` (66 KB) y `11_UNIVERSAL_DATA_ACQUISITION`
  (68 KB) no lo leí entero: son especificación normativa, no resultados.
- **Los `.docx` de `spec_v1.4.0/documents/`**: el propio `VERIFICATION_REPORT.md` declara que los
  trece cuerpos Word y Markdown son equivalentes, así que leí los Markdown.
- **Los parquet, npz y duckdb**: abrí `heldout.npz` (para recalcular el Brier) y conté líneas de dos
  `.jsonl.gz`. El resto (`atlas_incremental.duckdb` 23 MB, los parquet de metadatos, los `.npz` de
  Olender y OSMO) no los abrí.
- **No abrí ningún fichero de credenciales.** No encontré ninguno en la zona; tampoco lo busqué
  activamente más allá de no abrir `.env`, `auth.json` ni nada con aspecto de clave.
- **El repositorio `genesis-discovery`** está fuera de mi zona; solo leí su documentación copiada en
  `LMStudio-Workspace`.
