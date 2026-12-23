# Codex noviembre (zona D): 2026-11-09, 2026-11-10 y 2026-11-30

Lectura de solo lectura del 23 de diciembre de 2026. Zona asignada: las carpetas
`/Users/xavimartinezcontero/Documents/Codex/2026-11-09`, `2026-11-10` y `2026-11-30`
(las fechas 2026-11-17 a 2026-11-29 **no existen** en ese directorio; solo hay 11-01 a 11-07,
11-09, 11-10, 11-11, 11-15, 11-16 y 11-30, y las que no son mías quedan para otros agentes).

Todo el contenido de mi zona es **un solo proyecto: OLFUCKTORY** (plataforma de olfacción
computacional: predecir a qué huele una molécula y qué molécula hace falta para un olor), más su
repositorio derivado **OLFUCKTORY Next** (núcleo de datos científico reescrito desde cero).
No hay nada de CAMBRA, WeightLab, Interacciones, AQUA ni TRACE: el `grep` por
`weightlab|interaccion(es)_general|teorema.*interaccion` sobre las tres carpetas no devuelve
ningún archivo.

## 1. Inventario

Sin `node_modules`, `site-packages`, `.git` interno de contenido, `.venv` ni cachés contados aparte
(sí se recorrió `.git` y `__pycache__` porque están dentro de los clones; se señalan abajo).

| Carpeta | Archivos | Tamaño | Qué es |
|---|---:|---:|---|
| `2026-11-09/ayudame-a-hacer-unos-experimentos-de/work/chatgpt-20261109` | 2.124 | 293 MB | Clon aislado «Línea B» de MolOR (rama `chatgpt/20261109`), con `ESTADO.md`, `spec_v1.4.0/` y los pilotos R1–R10 |
| `2026-11-09/new-chat-2/work/historical-head` | 2.272 | 97 MB | Copia del `main` histórico de `~/genesis-discovery` para auditar |
| `2026-11-09/new-chat-2/work/candidate` | 1.781 | 98 MB | Rama candidata de demo `candidata-v1-20261109` |
| `2026-11-09/new-chat-2/work/next-audit` | 647 | 13 MB | OLFUCKTORY **Next** (repositorio nuevo, fases 1–3) |
| `2026-11-09/new-chat-2/outputs` | 1 | 20 KB | `OLFUCKTORY_Auditoria_Mac_2026-11-09.md` (informe final del día) |
| `2026-11-09/new-chat` | 0 | 0 | vacía |
| `2026-11-10` (new-chat y new-chat-2) | 0 | 0 | **vacías las dos** |
| `2026-11-30/new-chat` | 4.212 | 594 MB | Trabajo del 30-nov/1-dic: auditoría, atlas, plan, hitos 1–7, plataforma local |

Total medido: 10.251 archivos, 1.108.721.135 bytes. **4.503 son duplicados exactos por SHA-256**
(sobre todo `.py` y `.md` repetidos entre los tres clones del 09-nov y entre
`olfucktory-arranque-20261201` y el original). Inventario completo en
`…/agentes/codex_nov_d/inventario.tsv` (ruta, bytes, sha256 abreviado, ruta del original cuando es duplicado).

No encontré credenciales: no hay `auth.json`, `.env`, `.pem` ni `.key` en la zona.
Material descargado de terceros: no hay artículos ni páginas de terceros guardadas como tal; lo
único externo son **referencias con DOI y enlaces dentro de los informes** (Mombaerts 1996,
Stettler y Axel 2009, Sagar 2023, Kehl 2024, Pashkovski 2020, Kato 2022, fichas DANDI) y los
manifiestos de descargas (`var/olfucktory/downloads/fuentes_20261130/`, **fuera** de mi zona).

### Documentos principales de 2026-11-30 (los que leí enteros)

| Ruta (dentro de `/Users/xavimartinezcontero/Documents/Codex/2026-11-30/new-chat/`) | Qué es |
|---|---|
| `auditoria_olfucktory_20261201/AUDITORIA_OLFUCKTORY_20261201.md` | Auditoría técnica y científica completa (36 KB, 15 secciones, hallazgos A01–A14) |
| `revision_exhaustiva_olfucktory_20261201/LEER_PRIMERO.md`, `SEGUNDA_LECTURA.md`, `FLUJOS_VERIFICADOS.md`, `PROTOCOLO.md` | Atlas por expedientes y segunda lectura independiente de 8 hallazgos |
| `olfucktory-arranque-20261201/olfucktory/maestro/MASTER_EXECUTION_STATUS.md` | Foto de ejecución del 28-nov: 523 filas, bloqueos, suite, commits, riesgos |
| `olfucktory-arranque-20261201/olfucktory/maestro/OLFUCKTORY_MASTER_COMPLETION_REGISTER.md` | Registro maestro: ejes de estado, 24 contradicciones + 4 nuevas, 27 líneas cerradas |
| `olfucktory-arranque-20261201/olfucktory/maestro/RELEVO_GPT_20261130.md` y `RELEVO_CLAUDE_20261201.md` | Traspasos entre sesiones |
| `olfucktory-arranque-20261201/olfucktory/maestro/RESULTADOS_1_A_5_20261201.md`, `RESULTADOS_6_A_16_20261201.md`, `CIERRE_06_08.md`, `CIERRE_07.md`, `CIERRE_09.md`, `CIERRE_10.md`, `CIERRE_11_12.md`, `CIERRE_13_14.md`, `CIERRE_15.md`, `INTERCONEXION_20261201.md`, `RELECTURA_MULTINIVEL_20261201.md`, `ARRANQUE_PLATAFORMA_LOCAL_20261201.md`, `AUDITORIA_CEREBRO_VIRTUAL_20261201.md` | Resultados de los 16 puntos y auditoría del cerebro |
| `hito0{1..6}_olfucktory_20261201/HITO_0{1..6}.md` y `hito07_olfucktory_20261201/INFORME_H7.md` | Los siete hitos de ingeniería del 1-dic |
| `regionado_olfucktory_20261201/INFORME_REGIONES_Y_APRENDIZAJE.md` | Regiones, idioma neural, cuaderno compartido, Leonardo |
| `arranque_olfucktory_20261201/PLAN_MAESTRO.md`, `ALCANCE_523.md`, `DECISIONES_DE_ARRANQUE.md`, `UNA_MEDIDA_VARIOS_USOS.md` | Plan de construcción y cola de las 523 filas |
| `outputs/olfucktory-estat-20261201/Estat_OLFUCKTORY_20261201.md` | Estado pieza a pieza (en catalán) con fuentes y hashes |
| `continuidad_olfucktory_20261201/INDICE_ACTIVOS_20261201.md` y `onedrive/INFORME_ONEDRIVE_LOCAL.md` | Dónde está cada activo; inventario de OneDrive por metadatos |
| `work/cierre_1a5/*/INFORME.md`, `work/cierre_6a16/…` | Recibos reproducibles de cada punto |

Código y datos grandes (los `.py` de `olfucktory/`, `.duckdb`, `.npz`, `.parquet`, los ZIP de
entrega, `ATLAS_OLFUCKTORY.html` de 9,1 MB, `INVENTARIO_MODELOS.html` de 560 KB) solo se miraron
por propósito y por los resúmenes de resultados.

## 2. Qué es OLFUCKTORY y en qué estado quedó

Dos divisiones (Creation House e Industrial Applications) y siete pilares. Piezas reales:
dos bibliotecas DuckDB, detector «¿huele?», H18-R (perfil de olor de catálogo), MolOR (respuesta
receptor–molécula), percepción química directa, transporte nasal, glomérulos probabilísticos,
bulbo/piriforme, 14 regiones cerebrales, búsqueda y generación molecular, Perfume Engine,
aplicaciones industriales, coste y sostenibilidad.

**El veredicto propio, repetido en todos los registros: ninguna capacidad está terminada.**
0 validadas experimentalmente, 0 demostradas industrialmente, 0 PRODUCTION READY, en 523 filas
(`MASTER_EXECUTION_STATUS.md`, `OLFUCKTORY_MASTER_COMPLETION_REGISTER.md` §9 y §11.7).

## 3. Cifras, con su etiqueta

«Demostrado» = se ejecutó y se comprobó contra un control o contra el artefacto.
«Medido» = se midió o contó, sin control. «Comunicado» = lo dice un informe y no se recalculó.

### 3.1 Datos y bibliotecas

| Cifra | Etiqueta | Dónde |
|---|---|---|
| `library.duckdb`: 570.082 moléculas, 1.678.749 observaciones (todas GOLD), 85 fuentes, 618.320 predicciones, 16 tablas | medido (consultas DuckDB en solo lectura) | `2026-11-30/.../auditoria_olfucktory_20261201/AUDITORIA_OLFUCKTORY_20261201.md` §4; `2026-11-09/ayudame.../olfucktory/ESTADO.md` |
| `library_final8d_post_mac.duckdb`: 621.114 moléculas, 2.943.602 observaciones, 580 fuentes, 1.550.138 predicciones, 375 tablas, 4,9 GiB | medido | ídem, y `2026-11-09/new-chat-2/outputs/OLFUCKTORY_Auditoria_Mac_2026-11-09.md` |
| 0 observaciones huérfanas de molécula y 0 de fuente en ambas bibliotecas | demostrado (SQL) | auditoría §4 |
| 448 de 580 fuentes de final8d **sin `file_sha256`**; 34 de 85 en library | medido | auditoría §4 y hallazgo A13 |
| final8d mezcla tiers dentro de `observation`: 2.398.496 GOLD, 376.685 SILVER, 168.421 BRONZE; contradice el esquema «observation siempre GOLD» | demostrado | auditoría §4 |
| 805.899 valoraciones por participante sobre 505 IDs moleculares; 8.084 fórmulas; 96.957 líneas de ingrediente; 10.659.961 filas de mezclas virtuales | medido | auditoría Mac 09-nov |
| 239 de 580 fuentes admisibles (130 con atribución); las 341 restantes con restricciones | medido | auditoría Mac 09-nov |
| Banco empírico v1 **inválido**: su propio aviso documenta test pasado a train; usar v2 | comunicado (aviso del propio código) | `Estat_OLFUCKTORY_20261201.md`; `ARRANQUE_PLATAFORMA_LOCAL_20261201.md` |
| Saneo del banco: 25.479 filas salieron de TRAIN y 220.614 de DEV a exclusión; quedan 272.802 en TRAIN; índice v2 de 3.541.109 registros cotejado sin diferencias | demostrado (cotejo de IDs contra respaldo sellado) | `work/cierre_1a5/fuentes/Fuentes_y_reparto.md` |
| Saive: 5.328 filas en el examen reservado; CROWN aporta 0 filas de ajuste; Keller a 0,001 v/v: 0 filas de agrado en ajuste | medido | `ARRANQUE_PLATAFORMA_LOCAL_20261201.md` |

### 3.2 Modelos y pesos

| Cifra | Etiqueta | Dónde |
|---|---|---|
| 2.260 archivos serializados, SHA-256 de 9.314.033.713 bytes; 54 agrupaciones ligadas a 3.027 archivos de evidencia; 26 de 26 hashes esperados coinciden | demostrado | auditoría §2 y §5 |
| 12.774 cabeceras NumPy revisadas: 3.163 en carpetas de pesos, 567 candidatos, 3.646 datos/predicciones y **5.398 sin resolver como modelo** | medido | auditoría §5 |
| Registro de la nariz: 29 entradas (21 operativas técnicamente, 4 no disponibles, 3 experimentales, 1 bloqueada); `ACREDITADAS` = conjunto **vacío** | demostrado (módulo importado) | registro maestro §6 |
| Los 20 pesos H18-R cargan: 246.327 parámetros y 55 salidas por red; pliegues 4.900–4.928 ejemplos, finales 6.138 (RINT) y 2.382–2.515 / 3.050 (RNC) | demostrado (carga real) | auditoría §5 |
| MolOR: tabla congelada de 6.329 moléculas × 378 receptores; inferencia viva de 10 candidatos × 378 canales = **3.780 scores**, 201 genes distintos, 378 embeddings verificados | demostrado (verifiqué el JSON: `secuencias: 378`, `genes: 201`, 10 moléculas) | `hito07.../resumen_numerico.json`; `INFORME_H7.md` |
| Percepción directa: 18 valores z servidos y 12 abstenciones (6 servidos y 4 fuera de dominio × 3 objetivos: agrado, intensidad, familiaridad) | demostrado (verificado en el mismo JSON) | ídem |
| Brain químico congelado: 2.265 rasgos → embedding, 101 descriptores y 192 valoraciones; **el cargador provoca SIGSEGV al restaurar MPS**, carga bien con remapeo a CPU | demostrado (fallo reproducido) | auditoría §5 y hallazgo A05 |
| Nueve pesos de propiedades/seguridad cargan (3 RandomForestClassifier, 6 RandomForestRegressor, 1.054 dimensiones) **con aviso scikit-learn 1.9.1 frente a runtime 1.6.1** | demostrado | auditoría §5 y A08 |
| `nose.joblib` de la API antigua falla con `AttributeError` (clase `VirtualNose` serializada en `__main__`) | demostrado | auditoría §5 y A06 |
| Optimización del kernel del mapa perceptivo: mediana de 8,096 ms → 1,049 ms (7,72×), pico de memoria 74.933.132 → 5.880.892 bytes, con las 18 predicciones idénticas (diferencia 0,0) | demostrado (60 comparaciones intercaladas) | `INFORME_REGIONES_Y_APRENDIZAJE.md` |

### 3.3 Resultados científicos (lo poco que es positivo y lo mucho que no)

| Resultado | Etiqueta | Dónde |
|---|---|---|
| **Volatilidad medida mejora el detector «¿huele?»**: AUC 0,925 → 0,940 en 3.533 moléculas, diferencia pareada +0,0155 [+0,008; +0,024], gana en el 100 % de los remuestreos | demostrado (bootstrap pareado por esqueleto) | `2026-11-09/ayudame.../olfucktory/ESTADO.md` |
| **La dosis aporta**: AUC 0,710 → 0,731 [0,716–0,744] con log de dosis, sobre 32.742 medidas; la dosis sola da 0,541 | demostrado | ídem |
| **La potencia (EC50) se predice débilmente**: molécula+receptor r = 0,332, error 0,879 órdenes frente a 0,955 de solo molécula; aporte del receptor +0,076 [0,035; 0,116] | demostrado | ídem |
| Q7 (abstención) +0,02261 [+0,01844; +0,02629] frente a selección aleatoria y −20,4 % de Brier | comunicado (informe del 07-nov) | auditoría Mac 09-nov |
| MolOR de Microsoft: AUC 0,874 en 9.278 pares propios; sus perfiles son 38,8 % molécula / 48,0 % receptor / **13,2 % interacción**; sus 1.237 receptores son 252 proteínas y 249 están en su entrenamiento | demostrado (ejecución con sus pesos) | `ESTADO.md` |
| Los perfiles SILVER de MolOR **no aportan nada sobre un relleno constante**: ganancia +0,002 [−0,030; +0,035] frente a su placebo | demostrado (control placebo) | `ESTADO.md` (motor de aprendizaje activo) |
| G3: los receptores **empeoran** la predicción de olor percibido (directo 0,416, híbrido 0,359, híbrido barajado 0,369) | demostrado (negativo conservado) | `ESTADO.md` |
| Pilotos R1–R10 de MolOR: **ninguno supera su criterio**. R1 +0,0057 AP [−0,0169; +0,0278] (el +0,3524 inicial era fuga); R2 MAE 0,9151 frente a 0,8905 de la media del receptor; R4 ridge 0,1680 frente a 0,0577 del control; R6 0,1019 frente a 0,0975; R9 8,15 positivos/64 consultas frente a 7,64 mixta; R5 y R10 bloqueados por datos | demostrado y archivado | `2026-11-09/ayudame.../olfucktory/linea_b/CIERRE_R1.md` y `RESULTADOS_SEGUNDA_TANDA_R5_R10.md` |
| Foundation: TabDPT AUC 0,93093 y TabICL 0,94674; TabICL mejora el control físico pero queda inconcluso frente al campeón estructural; matriz de 884 celdas (562 ejecutadas, 142 bloqueadas por datos, 71 no aplicables, 56 pendientes, 21 por licencia, 20 desconocidas, 12 por cómputo) | comunicado | auditoría §6 |
| Foundation Grand Challenge: **18 de 22 tracks en DESCONOCIDO**, sin denominador; cobertura real 31 de 71 celdas pertinentes | comunicado/medido | registro maestro §11.4 (contradicción 17) |
| Gamma del bulbo (G-136): las cuatro pruebas confirmatorias **no aprobadas** (J entre −1,96 y −0,45, todos los IC por debajo del umbral), 48 matrices espectrales reproducidas | demostrado | `CIERRE_09.md` |
| Modulación descendente (G-184): 164 de 3.550 mitrales cambian su recuento; al cortar la inhibición granular→mitral los trenes son **idénticos** con y sin estimulación | demostrado | `CIERRE_09.md` |
| Presión de vapor, candidato afín: MAE 20.795,74 Pa frente a 21.915,28 del peso vigente (IC95 de la diferencia −6.966 a +3.345) y 43.824,70 de la media; **candidato inactivo** porque no supera ambos comparadores | demostrado (5.000 remuestreos por andamio) | `RESULTADOS_1_A_5_20261201.md`; `work/cierre_1a5/alternativa/INFORME.md` |
| Perfume: error de perfil 0,58958 (24 candidatas) → 0,40916 (128); con precio 0,33385 frente a 0,33432 del control (mejora 0,00047); se demuestra por geometría que **el objetivo 1,0 es inalcanzable** con mezcla lineal en las tres paletas (cotas 0,56365 / 0,39745 / 0,33385) | demostrado (prueba de cota inferior) | `CIERRE_11_12.md`, `HITO_03.md` |
| Coste: dos fórmulas a 636,14 y 583,00 USD/kg de concentrado (rangos 502,56–721,72 y 534,80–736,60); ambas **superan la diana de prueba de 100 USD/kg incluso en el extremo inferior** | medido (precios minoristas históricos, fecha máxima 2026-11-07) | `CIERRE_11_12.md`, `HITO_06.md` |
| Industrial: 18 candidatos, 8 con rango de precio, 5 superan la diana en el mejor caso, 13 indeterminados; 108 revisiones funcionales → 55 no evaluadas y 53 no propuestas; **0 candidatos con coste e impacto climático completos** | demostrado (ejecución real con CLI en proceso nuevo) | `HITO_06.md` |
| Descubrimiento: la generación iterativa **empata 4 veces y pierde 2** frente a modificar un paso; JSON reproducido byte a byte (SHA-256 `132eb139…`) | demostrado | `CIERRE_10.md` |
| Hipocampo: +0,0055 nats por ensayo sobre el vecino más próximo (104 personas, 711 ensayos), límite inferior −0,0039 → no aprobado; OFC conductual +0,018 nats, p ajustada 0,062 → inconcluso; perirrinal potencia 0,33 frente a 0,80 exigido | comunicado (expedientes históricos leídos) | `AUDITORIA_CEREBRO_VIRTUAL_20261201.md`; `INFORME_REGIONES_Y_APRENDIZAJE.md` |
| Vía química directa, fuera de muestra y en dominio: Spearman 0,445 agrado (503 casos), 0,257 intensidad (519), 0,288 familiaridad (424); MAE z 0,567 frente a 0,644 del control | comunicado | `AUDITORIA_CEREBRO_VIRTUAL_20261201.md` |
| El circuito de disparo **empeora** frente al vector receptorial crudo: Δ Pearson −0,1655 [−0,2096; −0,1184], Δ MAE +0,2447 | comunicado | ídem |
| NEMO: correlación media entre sujetos 0,0065 en 24 combinaciones región×tiempo; mediana de R² fuera de muestra **−0,0205** al predecir con química | comunicado | ídem |
| ds003487: 12.768 filas derivadas, 24 participantes; 22 sujetos bilaterales en amígdala/OFC/ínsula y 19 en piriforme temporal; **cero pares predicción–medición** | medido | `CIERRE_06_08.md`, `INTERCONEXION_20261201.md` |
| B-min (bulbo/piriforme): **cero pares nuevos admisibles** para sus cinco tareas; 9 pruebas pasan; dos procesos dan el mismo informe (SHA-256 `8dba6ced…`) | demostrado | `CIERRE_07.md` |

### 3.4 Estado de la máquina, con denominadores

| Cifra | Etiqueta | Dónde |
|---|---|---|
| Matriz maestra: **523 filas** (496 + 27 de la oleada 3), 36 columnas; 284 declaradas implementadas, 188 no, 51 vacías | demostrado (conté 523 filas en `COLA_523.csv`) | `MASTER_EXECUTION_STATUS.md`; `ALCANCE_523.md` |
| 0 EXPERIMENTALLY VALIDATED, 0 INDUSTRIALLY DEMONSTRATED, 0 PRODUCTION READY en las 523 filas; `E_validacion_experimental` = 0 de 523 (472 «NO», 51 sin dato) | demostrado (consulta sobre el CSV) | registro maestro §4, §11.2, §12.2 |
| Verificación técnica (tests corridos el día de la foto): 4 de 181 (ANEXO), 6 de 73 (producto), 3 de 20 (industrial), 0 de 14 (regiones) | medido | registro maestro §10 |
| Cotejo de los 7 pilares originales: **6 no aprobados, 1 inconcluso, 0 aprobados**; 25 módulos del convenio existen y solo **16 son alcanzables** desde los cinco orquestadores | demostrado (script `cotejo_pilares_originales.py`) | registro maestro §12.2 |
| `regiones.cuenta()`: 8 sin modelo, 2 programadas, 4 evaluadas, **0 validadas** (foto del 28-nov); el 30-nov pasa a 0 / 10 / 4 / 0 | demostrado (módulo importado) | registro maestro §6; `RELEVO_GPT_20261130.md` |
| Censo regional: **42 familias regionales, 12 motores no regionales, 25 aristas, 261 fuentes, 14 etapas** | demostrado (los conté en `MODELOS_POR_REGION_20261201.json`) | `olfucktory/maestro/MODELOS_POR_REGION_20261201.json` |
| De las 25 aristas: 10 de escenario, 3 de interfaz, 12 bloqueadas (clasificación informática); la anatómica agrupa 7 con evidencia humana, 2 de primates y 16 hipótesis; 50 de 75 parámetros mecanísticos desconocidos en humanos | comunicado/medido | `INTERCONEXION_20261201.md`; `AUDITORIA_CEREBRO_VIRTUAL_20261201.md` |
| Suite `tests_olfucktory_unit/`: **8.032 tests en 636 ficheros** (7.774 pasan, 25 fallan, 233 se saltan); `tests/` = 167 que mueren los 167 por PostgreSQL. La cifra «6.016 tests» de la memoria está vencida | medido (informe propio; los 636 ficheros verificados) | `MASTER_EXECUTION_STATUS.md` §8 |
| Suite sellada del 30-nov: 5 rojos / 9.319 verdes; del 1-dic sobre `43d7f528`: 6 rojos, 9 errores, 9.530 verdes (los 9 errores son la puerta de 6 GB de disco) | comunicado | `RELEVO_GPT_20261130.md` §2 y §7 |
| Suite del clon de arranque: 160 → 184 → 211 → 240 → 254 → 276 → 346 pruebas según el hito; 529 con el recorrido científico; **858 y luego 894** con las integraciones reales activadas | demostrado por cada hito (verifiqué 346 en `comprobaciones_h7.json`) | `HITO_0{1..6}.md`, `INFORME_H7.md`, `RESULTADOS_6_A_16_20261201.md`, `INTERCONEXION_20261201.md` |
| Cuaderno compartido: **3.798 predicciones archivadas** (3.780 scores + 18 valoraciones), 0 medidas nuevas, 0 promociones; la segunda ingesta excluyó los 3.798 duplicados | demostrado | `INFORME_REGIONES_Y_APRENDIZAJE.md` |
| Publicación: `origin/main` = `a6ade957`, saneado (119 blobs, 20.566 sustituciones de identidades); local y remoto con SHA distintos; **511 commits sin empujar** y 872 locales | medido | `RELEVO_GPT_20261130.md` §1; `MASTER_EXECUTION_STATUS.md` §9 |
| Disco del Mac: 13 GiB libres de 460 (98 % usado) el 28-nov; ~4,3 GiB al arrancar el 1-dic | medido | `MASTER_EXECUTION_STATUS.md` §7; `DECISIONES_DE_ARRANQUE.md` |
| OneDrive: 192.871 archivos y 17.163 directorios, 760.211.250.016 bytes lógicos, **todos con cero bloques asignados** (no residentes) | medido (solo metadatos) | `continuidad.../onedrive/INFORME_ONEDRIVE_LOCAL.md` |
| Leonardo: HOME con 159 directorios y 1.803 archivos a profundidad 3; 0 trabajos en cola y en la ventana de 24 h; saldo `AIFAC_P02_1714` 12.981 de 40.000 horas (32,5 %) | comunicado (lectura del titular por SSH) | `INDICE_ACTIVOS_20261201.md`; `MASTER_EXECUTION_STATUS.md` §6 |
| OLFUCKTORY Next: 825 tests en Ubuntu 24.04 y macOS 15, 5 jobs de CI en verde, mismo digest; recomendación **CONDITIONAL GO** a fase 4 | comunicado (CI de `8ec2f3a`) | `2026-11-09/new-chat-2/work/next-audit/docs/phase3/FINAL_RECOMMENDATION.md` |
| Next, robustez: la calibración 1.1.0 **no es robusta a la semilla** con catálogo de 6.000 (mediana de intensidad 0,653 ± 1,130; fracción con olor entre 0,18 y 0,99); la propiedad de duración se cumple en 1 de 20 semillas en la familia B | demostrado (20 semillas × 4 familias) | `…/docs/phase3/ROBUSTNESS_REPORT.md` |

## 4. Fallos reproducidos que conviene no perder

De la auditoría (`AUDITORIA_OLFUCKTORY_20261201.md` §7) y de la segunda lectura
(`SEGUNDA_LECTURA.md`), todos con ruta y línea:

| ID | Qué pasa | Dónde |
|---|---|---|
| A01 | 9.677 de 9.678 claves protegidas siguen en 292 parquets antiguos de la historia de Git; el saneo es incremental | historia del repositorio |
| A02 | La barrera de publicación solo consulta las capas L1–L6: «limpio» puede ser revisión parcial | `scripts/sanear_para_publicar.sh:27,32`, `scripts/saneo_callback.py:19` |
| A03 | El ciclo declara dos controles y acepta el intervalo de uno: se puede elegir qué control cuenta después de verlo | `ciclo_experimental.py:405,434` |
| A04 | Una corrida «REAL» acepta ruta sellada inexistente y una observación predicha frente a n declarado 1.000 | `ciclo_experimental.py:494,586` |
| A05 | Brain: SIGSEGV en `torch/storage.py` al restaurar MPS (mata el proceso sin excepción capturable) | `brain/gold_baselines.py:982` |
| A06 | La API antigua `olfucktory.app` no sirve la nariz moderna (`AttributeError`) | `app.py:26`, `nose.py:570` |
| A07 | Solo el módulo glomerular escribe `impulso_glomerular` y **nadie lo consume**: cambiar el transporte de 0 a 1 no cambia el impulso | `transporte_nasal.py:704`, `glomerulos_probabilisticos.py:449` |
| A09 | El QC experimental acepta identidad nula, réplicas fraccionarias y presión «25» con temperatura 100 | `aprendizaje_experimental.py:328,393` |
| A10 | Una cotización con otra especificación y fecha no ISO se acepta como comparable | `industrial/objetivo_economico.py:195,209,433` |
| A11 | El lector industrial pierde `veredicto_maximo=exploratorio` y devuelve «aprobado» | `industrial/estado_capacidades.py:613` |
| SL01 | La caché `_q` de consultas de dosis reutiliza rasgos entre consultas distintas (caché persistente) | `brain/eng_dynamics_v2.py:816–840`, `brain/encoders.py:72–109` |
| SL02 | `new_kinds` evalúa predicciones escaladas por fold contra una Y global (diferencia sintética 122,679 entre escalas) | `brain/eng_new_kinds.py:651–677, 883–948` |
| SL03 | La ficha mezcla pKa ácido y básico bajo un solo hueco y hereda el método de una fila | `huecos_ficha.py:195–214, 242–280` |
| SL04 | World: `log1p` sobre el valor dimensional sin convertir unidad; µg/L y mg/L equivalentes dan pesos distintos (Δ 0,298) | `world_samples.py:340–391` |
| SL05 | Trata porcentaje de área como masa y convierte pureza desconocida en 1 (cota inferior falsa) | `formulacion/naturales.py:90–129` |
| SL06 | MILP de formulación: precio desconocido → 0, así que minimizar coste prefiere lo desconocido (solo sin presupuesto activo) | `formulacion/optimizador.py:117–149` |
| SL07 | El demostrador industrial puede devolver `APROBADO` con una condición de dos y datos sintéticos (matizado: avisa en la respuesta) | `industrial/demostrador.py:361–413` |
| SL08 | `columns=` en `empirical_bank_v2` salta el filtrado por endpoint después de autorizarse el acceso | `empirical_bank_v2.py:547–577` |
| B-04 | Hay **identidad por nombre escrita en el árbol**, dentro del módulo que existe para impedirlo | `olfucktory/emision_identidad.py:48` y dos líneas de `test_literales_smiles_libres.py` |
| B-17 | Con `OMP_NUM_THREADS=2` y `lightgbm` importado, el GNN de H18 muere con SIGSEGV: un lote salió con rc 139 y **96 tests desaparecieron sin un solo rojo** | `olfucktory/h18/gnn.py:89`; causa raíz: `torch.set_num_threads(2)` cableado en once módulos |

Las cuatro primeras correcciones (ARR-001 a ARR-004) del 1-dic atacan SL01, SL06, SL04 y SL08,
con 79 pruebas aisladas aprobadas, en el clon `olfucktory-arranque-20261201`, sin fusionar.

## 5. Lo desfavorable, en claro

1. **Nada está validado experimentalmente.** 0 de 523 filas; el cotejo de los siete pilares
   originales da 6 no aprobados y 1 inconcluso. Los informes que decían
   «EXPERIMENTALLY_VALIDATED» usaban contrastes retrospectivos.
2. **Tres predictores se dieron por validados con material de examen dentro.** Umbral (83–97 % de
   sus moléculas protegidas), agrado (93,75 %; R² negativo en limpio) e intensidad bajaron al
   limpiar el 26-nov. **Las demás cifras favorables del 5-nov no se han reauditado** y por eso
   figuran como INCONCLUSIVE.
3. **La máquina sigue sirviendo capacidades con veredicto FAILED** (umbral previsto, generador
   evolutivo, índice de seguridad agrupado, vía mecanicista) y `machine.py` sigue llamándolas.
4. **El puente nariz→cerebro no existe de verdad**: A07 demuestra que el transporte no influye en
   los glomérulos, y no hay correspondencia validada entre los 378 canales MolOR, los 400 del
   bundle histórico y los 127 proxies de Migliore. Las 14 regiones tienen 0 señal humana propia.
5. **Perfume e industrial no pasan de hipótesis numéricas**: el objetivo del brief es inalcanzable
   con mezcla lineal, no hay panel que mida la mezcla, el coste real dobla seis veces la diana y
   el impacto climático está en cero candidatos con datos.
6. **MolOR no aporta como entrada**: sus perfiles sintéticos no baten un relleno constante y el
   87 % de su información son dos números (molécula activa, receptor promiscuo).
7. **Trazabilidad de datos incompleta**: 448 de 580 fuentes sin hash, tiers mezclados en
   `observation`, 26 de 54 agrupaciones sin código localizado en su carpeta y 27 sin prerregistro.
8. **Riesgo de exposición de identidades**: la historia de Git conserva claves protegidas (A01),
   la barrera es parcial (A02) y hay identidad por nombre en el árbol (B-04). La decisión del
   titular fue **no reescribir la historia**; el único control es el gancho de pre-push.
9. **Medición poco fiable por el propio entorno**: lotes que mueren sin resumen (B-17), árbol
   compartido que se mueve mientras se mide, manifiesto de reproducibilidad «nacido vencido»
   (191 de 193 entradas cuadran) y tres días (26 a 28-nov) sin versionar.
10. **Dos juegos distintos de «siete pilares» y un tercero de nueve sistemas**, sin ningún
    documento que los reconcilie; 0 de los 7 nombres de la Master Spec aparecen en la columna
    `pilar` del CSV.
11. **Next no es robusto todavía**: su calibración depende de la semilla y su GO es condicional.
12. **Cifras del mismo hecho con denominadores distintos** (ver §6).

## 6. Contradicciones internas que detecté al cotejar

| Cifra A | Cifra B | Comentario |
|---|---|---|
| «24 conexiones declaradas» (`RESULTADOS_6_A_16_20261201.md`, `CIERRE_06_08.md`) | «Las 25 conexiones censadas» (`INTERCONEXION_20261201.md`) y **25 aristas** en `MODELOS_POR_REGION_20261201.json` | El JSON del 1-dic tiene 25; la tabla de 24 es anterior. Conté las aristas: son 25 |
| «254 fuentes» con hashes verificados (`INFORME_REGIONES_Y_APRENDIZAJE.md`, `Estat_…md`) | «261 fuentes del censo» (`AUDITORIA_CEREBRO_VIRTUAL_20261201.md`) y **261** en el JSON | Conté 261 en `catalogo_fuentes`. El 254 corresponde a una corrida anterior del mismo censo |
| 259 registros de fuentes descargadas, 210 ficheros presentes (`INDICE_ACTIVOS_20261201.md`) | 254 / 261 del censo | Son cosas distintas (descargas frente a censo de modelos): no deben sumarse |
| MAE de interacciones 0,217 frente a 1,076 «sobre 101 medidas / 22 matrices» | el mismo dato «sobre 8 medidas» en `EXP_B` | Lo señala el propio registro maestro §8.9 |
| Coste: 18 fórmulas con cobertura «de 1.520» frente a «de 1.430»; 639 frente a 619 identidades con precio | — | Ninguno de los dos informes explica la diferencia (§8.9) |
| «6.016 tests» en la memoria del proyecto | 8.032 medidos | La memoria está vencida (§8 de `MASTER_EXECUTION_STATUS.md`) |
| «1,1 GiB libres» en el encargo y «3,4 GiB» en la foto previa | 13 GiB medidos | Corregido por la propia tarea (§7) |
| `registro_finalizacion.py`: 10 integradas / 11 implementadas / 6 no implementadas | 21 integradas / 6 no implementadas tras corregir tres cegueras del generador | El inventario no miraba dentro de worktrees ni veía `from olfucktory import X` (§13.2) |

## 7. Pendientes que el propio proyecto deja escritos

Del orden en `MASTER_EXECUTION_STATUS.md` §3, `RELEVO_GPT_20261130.md` §6 y
`INFORME_REGIONES_Y_APRENDIZAJE.md`:

1. **Sin pedir permiso** (defectos propios, baratos): B-04 (quitar la identidad por nombre),
   B-09 (`clave_valida` debe validar la InChIKey completa: hoy `puedo_emitir` con 14 mayúsculas
   más basura devuelve `True`), B-13 a B-16 (cerrar los cuatro rojos), B-10 (cuatro huecos del
   detector AST), B-07 (segunda raíz de protección en `nariz/proteccion.py:84`), B-19 (desglosar
   los 18 tracks DESCONOCIDO leyendo informes ya en disco, sin cómputo), B-18 (PostgreSQL local
   para los 167 tests que mueren).
2. **Verificación**: volver a correr la suite entera (~80 min) mirando el **código de salida** de
   cada lote y sellar el recuento; repetir la auditoría de las cifras favorables del 5-nov.
3. **Construcción**: cerrar el contrato de evidencia y carga (A03–A11), entorno reproducible por
   familia de pesos, conectar de verdad transporte→receptores→glomérulos→bulbo, cablear los
   objetivos de perfume en la cadena creativa, y cerrar las 188 filas «no implementadas».
4. **Datos y medidas (solo el titular)**: panel propio ASTM E679 de umbral (100 moléculas), panel
   de agrado, laboratorio para liberación y estabilidad, cotizaciones industriales por kg,
   señal humana por región, acceso a NEMO y al dataset de la ínsula, licencias de TabPFN y
   Neuralk Seldon, y el **certificado SSH de CINECA (2FA)**.
5. **Fronteras que no se tocan**: MCE-06 bloqueado por revisión humana (un filtro de seguridad
   cortó ese trabajo dos veces el 28-nov; no se retoma, no se reformula, no se aborda por otra
   vía); campaña EC50 cerrada (harían falta del orden de 1.100 medidas nuevas para empatar y
   1.700 para aprobar); Kehl E1–E9 nunca en crudo; 27 líneas cerradas por decisión expresa;
   validar percepción solo con humanos o primates, nunca roedor.
6. **Decisiones del titular pendientes**: qué se hace con los 3.782 literales no emitibles (318
   ficheros), permiso sobre `machine.py` (sellado, único decisor de emisión sin migrar), de dónde
   sale la categoría IFRA (0 de 1.520 fórmulas la declaran), si la receta de tests pasa a
   `OMP_NUM_THREADS=1`, si se sanean y publican las siete ramas «Rescate», y los 101 bloqueos por
   dato del programa experimental.

## 8. Cruce con el trabajo ya hecho en esta campaña

- `AUDITORIA_WEIGHTLAB.md` y `MATRIZ_INTERACCIONES.csv` del espacio de trabajo **no mencionan
  OLFUCKTORY ni una sola vez** (`grep -c -i olfucktory` = 0 en ambos). Todo lo de este informe es
  **NUEVO** respecto a ellos; **no hay nada que CONTRADIGA** lo que esos dos archivos afirman,
  porque cubren otro proyecto (WeightLab, cuantización 4 bits, Órbitas e Interacciones AI).

## 9. Qué no he leído, y por qué

- El código Python en sí (≈6.400 `.py` entre los cuatro clones): solo propósito y resúmenes de
  resultados, según el encargo.
- `ATLAS_OLFUCKTORY.html` (9,1 MB), `INVENTARIO_MODELOS.html` (560 KB), `PLAN_MAESTRO.html` y los
  `MICROTAREAS.html` / `PARALELISMO.html` (15,5 MB cada uno): son renders de los `.md` y CSV que
  sí leí.
- Los expedientes largos de `revision_exhaustiva_olfucktory_20261201/expedientes/` (aux_neu76.md
  de 230 KB, creacion_industrial.md de 120 KB, y otros 14): leí `LEER_PRIMERO.md`,
  `SEGUNDA_LECTURA.md`, `FLUJOS_VERIFICADOS.md` y `PROTOCOLO.md`, que los resumen y fijan su alcance.
- `MASTER_TODO_COMPLETO.md` (760 KB), `MICROTAREAS.md` (3,5 MB), `TAREAS.md` (970 KB) y la
  `spec_v1.4.0` completa del 09-nov: son de grano más fino que una capacidad (234 requisitos OLF y
  5.540 microtareas) y el propio registro maestro dice que no se desglosan fila a fila.
- Las 16 secciones restantes de `ESTADO.md` del 09-nov (biofísica, bolsillo, POM, consOR,
  mezclas): leí sus titulares y las cinco secciones con resultados decisivos.
- Los ZIP de entrega (`OLFUCKTORY_CONOCIMIENTO_20261201.zip` de 15,9 MB y los siete de hitos): no
  los descomprimí; su contenido está desplegado en las carpetas hermanas.
- JSON y Parquet grandes (`inventario_numpy.json` 1,03 MB, `mapa_entrenamientos.json` 1,1 MB,
  `aux_vocabulario.json` 1,0 MB, resultados de hitos): abrí solo
  `hito07/resumen_numerico.json`, `comprobaciones_h7.json`, `MODELOS_POR_REGION_20261201.json`,
  `COLA_523.csv` y `HALLAZGOS_A_ACCIONES.csv` para comprobar cifras.
- `/Users/xavimartinezcontero/genesis-discovery` y `var/olfucktory/` (donde están los pesos, los
  datos y los expedientes citados): **fuera de mi zona**, no abiertos.
- Nada de Leonardo ni de OneDrive: sin red, y en mi zona solo hay informes sobre ellos.
