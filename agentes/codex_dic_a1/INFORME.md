# Informe · Codex diciembre 2026 (1 al 10) · mitad 1

Agente `codex_dic_a1`. Lectura en solo lectura del 23-dic-2026.
Zona asignada: `/Users/xavimartinezcontero/Documents/Codex/2026-12-01` a `2026-12-10`, mitad 1
(líneas impares de la lista de documentos ordenada con `LC_ALL=C sort` por ruta completa).
Los informes finales, traspasos, HANDOFF y README de la raíz se leen enteros, como indica el reparto.

**Resumen en una línea:** en estas fechas solo hay un proyecto, OLFUCKTORY. El 1 de diciembre es un
plan (13 steps, propuesta); el 2 y 3 de diciembre son una auditoría muy completa y una campaña de
revalidación computacional con resultados mayoritariamente *inconclusos* o *exploratorios*, un
puñado de resultados positivos acotados y un cierre que se declara **pendiente** de ejecutar en el
superordenador Leonardo.

---

## 1. Qué hay en la zona (inventario)

Exclusiones aplicadas: `node_modules`, `site-packages`, `.git`, `.venv`, `venv`, `__pycache__`,
`.cache`, `.pytest_cache`, `.mypy_cache`. No se siguen enlaces simbólicos.

| Medida | Valor |
|---|---:|
| Archivos regulares en la zona | 28.967 |
| Bytes (lógicos) | 4.531,4 MB |
| Documentos redactados (.md .txt .docx .pdf .html) | 3.067 |
| Documentos únicos por SHA-256 | 824 (59,9 MB) |
| Duplicación exacta de documentos | 73 % de las copias son repetidas |

La duplicación viene de que el mismo árbol de código se copió cinco o seis veces el 2 de diciembre:
`work/leonardo_integral/codigo_cierre_revision/`, `codigo_release_final/`,
`release_metadata_20261203/codigo/`, `work/olfucktory-validation/` (clon),
`work/publication-handoff-final-20261203/exportacion/` y los `export-0x` de `publication-tests/`.

### Carpetas por fecha

| Ruta | Archivos | MB | Qué es |
|---|---:|---:|---|
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-01/referenced-chatgpt-conversation-this-is-an` | 143 | 57,0 | Plan maestro de implementación (docx + cinco renders idénticos del PDF + texto fuente) |
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-01/new-chat` … `new-chat-6`, `retoma-olfucktory-desde-este-mac-entra` | 1 | 3,25 | Solo una imagen generada; sin documentos |
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-02/qui` | 28.755 | 4.430 | **El grueso**: auditoría global, reparación de ingeniería y publicación, campaña científica V1→V3, traspaso del 3-dic |
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-03/como-harias-el-llm-x20-olfucktory` | 69 | 40,5 | Solo `swift-build.log` y `swiftcache/`; ningún documento redactado |
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-04/new-chat` | 0 | 0 | Vacía |
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-09/new-chat` | 0 | 0 | Vacía |

No existen carpetas del 5, 6, 7, 8 ni 10 de diciembre.

### Proyectos encontrados

Solo **OLFUCKTORY** (nariz/cerebro olfativo artificial, antes GENESIS). No hay rastro de OLFUCKTORY
aparte en forma de WeightLab, CAMBRA, AQUA, TRACE ni el proyecto «Interacciones». Lo único con ese
nombre son dos módulos del propio OLFUCKTORY,
`.../codigo_cierre_revision/olfucktory/industrial/interacciones.py` y `motor_interacciones.py`, que
tratan interacciones entre ingredientes de una fórmula: no tienen relación con el proyecto
Interacciones. Por eso el cruce pedido con `AUDITORIA_WEIGHTLAB.md` y `MATRIZ_INTERACCIONES.csv`
sale vacío (además, ninguno de esos dos ficheros menciona OLFUCKTORY: 0 coincidencias).

### Material de terceros descargado (no leído, se declara)

Existe y se descarta por ser de terceros, no trabajo del usuario:
`.../qui/work/olfucktory-validation/var/olfucktory/downloads/` (29 subcarpetas: `dream2025_satarifard`,
`zenodo_sweep`, `gaps5_zenodo`, `informe121_r23_alphafold_uniprot`, `retos_olfativos`, `opsin`,
`ligandos_ccd_20261116`, `retrosynthesis`…), `.../var/olfucktory/staging/` (volcados crudos de
Liverpool, Osmo, Rhea, Enzyme, OSF) y `.../foundation/licenses/` (licencias de rdkit, chemprop,
openmm, pyscf, langgraph, aizynthfinder).

---

## 2. Documentos leídos enteros

| Ruta | Qué aporta |
|---|---|
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-02/qui/work/executive_audit.md` | Diagnóstico global del 2-dic |
| `.../qui/work/science_audit.md` | Auditoría científica y de datos |
| `.../qui/work/code_audit.md` | Auditoría de ingeniería (ENG-01…ENG-06) |
| `.../qui/work/leonardo_audit.md` | Mac + Leonardo: cuotas, integridad, horas |
| `.../qui/work/product_assessment.md` | Producto y visión (ocho hallazgos) |
| `.../qui/work/computational_foundation_hnb08.md` | Reevaluación HNB08 y Foundation v2 |
| `.../qui/work/engineering_repair_summary.md` | Cierre de ingeniería |
| `.../qui/work/publication_repair.md` | Reparación de publicación y CI |
| `.../qui/work/evaluacion_cientifica_20261202/INFORME_V3.md` | Campaña científica vigente (siete fases) |
| `.../qui/work/olfucktory-validation/HANDOFF_CLAUDE_20261203.md` | **Traspaso vigente** |
| `.../qui/outputs/OLFUCKTORY_Avance_2026-12-03.json` | Recibo del avance local |
| `.../qui/outputs/OLFUCKTORY_Validacion_computacional_2026-12-03.html` | Informe final publicado (tabla por capacidad) |
| `.../qui/work/handoff_20261203/CUSTODIA.json` y `preservar.py` | Acta y script de la copia de custodia |
| `.../maestro/HOJA_DE_RUTA_HNB_20261201.md` | Hoja de ruta HNB-01…HNB-12 con veredictos |
| `.../maestro/OLFUCKTORY_MASTER_COMPLETION_REGISTER.md` | Registro maestro: estados, porcentajes, 14 contradicciones, 27 líneas cerradas |
| `.../molecular_map/docs/LIMITACIONES_CIENTIFICAS.md` | Qué está demostrado / hipotético / no construible en el mapa |
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-01/.../work/render_text.txt` | Texto completo del plan maestro (32 páginas) |

Leídos por tramos: `maestro/MASTER_CAPABILITY_MATRIX.md` (134 KB, 523 filas),
`maestro/auditoria_20261202/AUDITORIA_HNB16_22_20261202.md`, `github_audit.md`,
`OLFUCKTORY_Auditoria_global_2026-12-02.html`.

---

## 3. Hallazgos con cifra

Etiquetas: **demostrado** = comprobado con datos y control, con intervalo; **medido** = se ejecutó y
se guardó el número, sin que acredite capacidad científica; **solo comunicado** = lo dice un informe y
no se ha recalculado aquí.

### 3.1 Ciencia

| # | Hallazgo | Cifra | Etiqueta | Archivo |
|---|---|---|---|---|
| 1 | HNB08: la vía directa H18-R gana al control tonto de peso/logP | AUROC 0,769315 frente a 0,620772 | **demostrado** (recalculado y comprobado por mí contra el NPZ de métricas) | `.../qui/work/science_metrics_recomputed.json` |
| 2 | Añadir el bulbo no mejora: el híbrido pierde | 0,767930 frente a 0,769315; Δ −0,001385 IC95 [−0,002745; −0,000340] | **demostrado** (resultado negativo) | `.../qui/work/validation-computational/hnb08-outer-fijo/RESULTADOS.json` |
| 3 | La lectura del bulbo sola es casi un azar informado | AUROC 0,642227; MolOR sin bulbo 0,645558 | medido | mismo |
| 4 | Foundation v2 · TabICL mejora el ranking pero sigue exploratorio | 0,945468 frente a campeón 0,931909; Δ +0,013560 IC95 [0,008174; 0,019745] | medido, veredicto EXPLORATORIO (vio v1 antes) | `.../qui/work/validation-computational/foundation-evaluacion-final/RESULTADOS.json` |
| 5 | Foundation v2 · TabDPT y MITRA no mejoran | TabDPT 0,931160 (Δ −0,000749); MITRA 0,917721 (Δ −0,014188, IC95 todo negativo → **no aprobado**) | medido | mismo |
| 6 | HNB09 mezclas: inconcluso, el motor no gana al control de solapamiento | 196 pares (31 Bushdid + 73 Ravia + 92 Snitz); Bushdid motor 0,4861 frente a control 0,6430 | **demostrado como no superioridad**, inconcluso por potencia | `.../qui/work/evaluacion_cientifica_20261202/CAMPANA_VIGENTE_V3.json` |
| 7 | HNB10: «aprobado» significa ganar a un nulo permutado, no a un rival | AUROC catálogo 0,8412 (molécula) y 0,7918 (andamio); correlación por persona 0,0594–0,0962 | medido | `.../maestro/HNB10_VALIDACION_20261201.md` (citado en V3) |
| 8 | HNB22 personalización: gana a la población y pierde contra un control personal sencillo | CRPS 15,0846 frente a 15,7712 (−4,35 %); control de las propias valoraciones 14,7900 | **demostrado** (y el contraste adicional +1,99 % no acredita ventaja) | `CAMPANA_VIGENTE_V3.json` |
| 9 | HNB16 variabilidad: descalibrada, inconclusa por potencia | cobertura nominal 80 % → agrado 73,98 %, intensidad 78,89 %; potencia previa máx. 0,425 | medido | `science_metrics_recomputed.json` |
| 10 | HNB14: los dos únicos aprobados claros de la campaña | habituación: reducción MAE 0,512 IC95 [0,274; 0,755]; equilibrio UNIFAC: 0,762 [0,693; 0,832] | **demostrado en su hipótesis acotada** | `CAMPANA_VIGENTE_V3.json` |
| 11 | HNB19 neuromodulación: sin señal primaria | 44 sujetos, 73 parcelas, R² ajustado 0,1244, p de 10.000 rotaciones = 0,2662 | medido, exploratorio | `OLFUCKTORY_Validacion_computacional_2026-12-03.html` |
| 12 | HNB20 memoria y HNB21 emoción: sin potencia | HNB20 rho −0,176 / +0,127, p≈0,728, potencia 0,078 y 0,055; HNB21 EEG con **un solo** olor admisible | medido | mismos |
| 13 | MolOR precalculado | 6.329 moléculas × 378 secuencias = 201 genes/proteínas; 0 valores no finitos; 151 moléculas fuera de dominio, en CSV aparte | **demostrado** (comprobado por mí en el JSON de métricas) | `science_metrics_recomputed.json` |
| 14 | EC50 CLEAN realmente utilizable | 126 filas/56 moléculas antes de filtrar; **124 filas, 54 moléculas, 42 receptores** tras el filtro; mediana 2 receptores por molécula | **demostrado** | `science_audit.md`, `.../qui/work/science_ec50_molor.json` |
| 15 | Integridad de artefactos | 148 de 148 sumas SHA-256 coinciden en 20 carpetas HNB | **demostrado** (integridad, no veracidad) | `science_audit.md` |
| 16 | Biblioteca molecular | 570.082 moléculas (`library.duckdb`) y 621.114 (ampliada); con descriptor perceptivo solo 12.315 y 34.247 | **demostrado** por consulta DuckDB en solo lectura | `science_audit.md` |
| 17 | Derechos de las observaciones | 1.273.325 `admisible` + 51.821 `admisible_con_atribucion` (45,0 %); 1.332.385 `internal_research_only`; 285.569 `owner_asserted_unverified` | medido (etiquetas internas, no dictamen legal) | `science_audit.md` |
| 18 | H7 (ruta neuronal) en Mac | 10 moléculas, 378 canales, 201 genes, 3.780 scores; de 30 objetivos → **18 valores y 12 abstenciones**; las seis fórmulas no emiten percepción de mezcla | medido | `OLFUCKTORY_Avance_2026-12-03.json` |

### 3.2 Estado real del programa (registro maestro)

| # | Hallazgo | Cifra | Etiqueta | Archivo |
|---|---|---|---|---|
| 19 | La matriz maestra de capacidades | **523 filas** y 36 columnas (496 + 27 de la oleada 3), en 11 bloques que **se solapan y no se suman** | **demostrado** (contadas por mí en el CSV) | `.../maestro/MASTER_CAPABILITY_MATRIX.csv` |
| 20 | Los tres ceros que mandan | **0 EXPERIMENTALLY VALIDATED, 0 INDUSTRIALLY DEMONSTRATED, 0 PRODUCTION READY** | **demostrado** | `OLFUCKTORY_MASTER_COMPLETION_REGISTER.md` §4 |
| 21 | Reparto de estados (una fila puede llevar varios) | SPECIFIED 437, IMPLEMENTED 284, COMPUTATIONALLY EVALUATED 205, RESEARCH ONLY 121, FAILED 97, INCONCLUSIVE 76, BLOCKED BY DATA 63, TECHNICALLY VERIFIED 33, PREDICTIVELY VALIDATED 24 | **demostrado** (recuento mío sobre el CSV) | mismo CSV |
| 22 | Regiones del cerebro olfativo | `regiones.cuenta()` = 8 sin modelo, 2 programadas, 4 evaluadas, **0 validadas** (de 14) | solo comunicado, verificado en su día en disco | registro maestro §6 |
| 23 | Modelos de la nariz | 29 entradas: 21 operativas (20 son pliegues/semillas de H18-R + la biblioteca), 4 no disponibles, 3 experimentales, 1 bloqueada. El conjunto `ACREDITADAS` está **vacío** | solo comunicado | registro maestro §6 |
| 24 | Líneas cerradas por decisión expresa | 27 (LC-01…LC-27), entre ellas «validar regiones humanas con roedores: nunca» | — | registro maestro §7 |
| 25 | Demostradores del 30-nov | 8 de 11 recorridos completos, 2 parciales, 1 no ejecutable; **0 de 11 con validación experimental** y 0 de 11 con preparación industrial | solo comunicado | `.../maestro/CORRIDA_P8_DEMOSTRADORES_20261130.md`, citado en `product_assessment.md` |

### 3.3 Ingeniería, publicación y operación

| # | Hallazgo | Cifra | Etiqueta | Archivo |
|---|---|---|---|---|
| 26 | El paquete instalable no llevaba sus recursos (ENG-01) | wheel de 9.280.129 bytes con **1.253 Python y 0 JSON/HTML/bundle**; `Administrador.estado()` da `FileNotFoundError` | **demostrado** con reproducción | `code_audit.md` |
| 27 | Reparado el mismo día | wheel nuevo 15.855.986 bytes, smoke de recursos y CLI correcto fuera del checkout | medido | `engineering_repair_summary.md` |
| 28 | La copia de GitHub no era equivalente a la del Mac | mismo conjunto: **126 pasadas / 2 omitidas en Mac** frente a **120 / 6 fallos / 2 en GitHub**; 22 ejecuciones CI seguidas fallidas desde el 30-nov | **demostrado** | `executive_audit.md`, `github_audit.md` |
| 29 | Cerrado: exportación 03 y CI en verde | 1.329 pasadas / 19 omitidas / 0 fallos; CI remoto SUCCESS con 1.331 pasadas | medido | `publication_repair.md` |
| 30 | Pruebas ejecutadas por la auditoría de ingeniería | 1.271 pasadas y 13 omitidas (subconjunto), 2.379 Python parseados sin error de sintaxis | medido, **no es la suite completa** | `code_audit.md` |
| 31 | Recuento consolidado final de la suite | 11.849 pasadas y 252 omitidas; 12.101 nodeids únicos, 0 fallos | solo comunicado (por unión de nodeids; el propio traspaso avisa de no sumar los 53 de la regresión) | `HANDOFF_CLAUDE_20261203.md` §3 |
| 32 | Entorno de inferencia incompatible (ENG-02) | modelos serializados con scikit-learn 1.9.1 cargados con 1.6.1 (`InconsistentVersionWarning`) en rutas antiguas de `Machine` | **demostrado** | `code_audit.md` |
| 33 | El README no describe el repositorio (ENG-06) | índice Git con 8.035 rutas, **4.377 bajo `var/`** (828 parquet, 1 duckdb, 2 sqlite) aunque el README dice «solo código e informes» | **demostrado** | `code_audit.md` |
| 34 | Equivalencia Mac ↔ paquete anterior | 23.346 valores comparados, 0 discrepancias; solo dos literales de texto cambiados | medido | `OLFUCKTORY_Avance_2026-12-03.json` |
| 35 | Copia de custodia del trabajo | 5.866 archivos y 563.824.883 bytes inventariados; índice mínimo previo de **542 archivos y 120.419.373 bytes** (contado por mí) | **demostrado** | `handoff_20261203/CUSTODIA.json`, `work/INVENTARIO_EVIDENCIAS_HANDOFF_20261203.json` |
| 36 | Almacenamiento | Mac 460 GiB totales, ~10 GiB libres (98 %); checkout 304.963 archivos / 103.958.223.087 bytes; Leonardo HOME 48,24/50 G, WORK 947,4 G/1 T | medido | `leonardo_audit.md`, `local_inventory.json` |
| 37 | Cómputo en Leonardo | 40.000 horas asignadas, 13.011 consumidas, **26.989 restantes** hasta el 26-ene-2027; son horas de contabilidad local, **no horas GPU** | medido | `leonardo_audit.md` |
| 38 | La biblioteca principal sí tiene copia exacta fuera del Mac | `library.duckdb` 438.841.344 bytes, SHA-256 idéntico en Leonardo (`07bc6d87db56…`) | **demostrado** | `leonardo_audit.md`, `library_local_sha256.txt` |

---

## 4. Lo desfavorable (lo que conviene no olvidar)

1. **Nada está validado experimentalmente.** 0 de 523 filas con medida tomada después de congelar una
   predicción, 0 demostraciones industriales, 0 PRODUCTION READY.
2. **El bulbo no aporta.** HNB08 con el apilado corregido deja el híbrido por debajo de la vía directa,
   de la permutada y de un simple recalibrador sin bulbo.
3. **Etiqueta peligrosa viva:** MOXMIX figura en el inventario como `especie: humano`,
   `unidad_independiente: persona`, `uso: validar_humano`, y su fuente primaria son **sensores de óxido
   metálico**. HNB09 lo excluyó, pero el inventario común conserva el error
   (`maestro/FUENTES_HNB01_DECLARADAS_20261202.json`, líneas 1001-1011).
4. **Incidente de admisibilidad:** la V1 de la campaña leyó y recalculó siete pares de DREAM 2025 pese
   a la prohibición expresa; la versión se retiró y HNB09 se rehízo con 196 pares
   (`evaluacion_cientifica_20261202/INCIDENTE_DREAM_20261202.json`).
5. **La unión por EC50 pierde especificidad química:** se hace por los 14 primeros caracteres del
   InChIKey (conectividad); las 54 conectividades casan con 125 identidades completas y 19 tienen
   variantes estereoquímicas comprobadas. Puede trasladar una EC50 medida a un estereoisómero distinto.
6. **La máquina sigue sirviendo pasos con veredicto FAILED** (umbral previsto, generador evolutivo, vía
   mecanicista) y `hedonic.py` no llama a ninguna puerta de exclusión.
7. **Artefactos sellados y documentación dan veredictos distintos:** `hnb16_20261201/RESULTADOS.json`
   no lleva veredicto global y `hnb22_…_l1_estricta/RESULTADOS.json` conserva «H2 no aprobado» donde el
   prerregistro obliga a «inconcluso por potencia». No usar el JSON crudo para un panel.
8. **Semántica GOLD/SILVER/BRONZE contradictoria:** el contrato promete «observation siempre GOLD» y la
   base ampliada tiene 2.398.496 GOLD, 376.685 SILVER y 168.421 BRONZE en `observation`.
9. **Motores con nombre y cuerpo vacío:** `formulacion/liberacion.py` («Delivery Technology Engine»)
   devuelve «no se predice»; `headspace.matrices_calibradas()` devuelve `[]`.
10. **Las mismas cifras con denominadores distintos** (MAE de interacciones sobre 101 medidas o sobre 8;
    coste sobre 1.520 o sobre 1.430 fórmulas). Ningún informe explica la diferencia.
11. **Ruta de pruebas destructiva habilitada por defecto:** `pyproject.toml` apuntaba a `tests`, cuyo
    `conftest.py` ejecuta `DROP SCHEMA public CASCADE`, mientras el README prohíbe correrlo.
12. **Tres «validados» del 5-nov eran material de examen contaminado** (umbral, agrado, intensidad):
    en limpio quedan FAILED/INCONCLUSIVE, con 83-97 % de moléculas protegidas en algunas cabezas.
13. **Margen de disco crítico:** ~10 GiB libres en el Mac el 2-dic (458 MiB el 23-dic), HOME de Leonardo
    al 97 %. Ninguna prueba de recuperación integral de la entrega vigente.
14. **El plan del 1-dic no es una auditoría:** el propio documento declara que sus capacidades,
    entregables y criterios «no equivalen a funcionalidades ya disponibles».

---

## 5. Pendientes que dejan estos días

1. Renovar la autenticación CINECA en el Mac (caducada; el cliente rechazó Device Authorization Grant).
2. Copiar los **385 archivos autorizados (2.189.774.929 bytes)** al destino H7 y reutilizar 58 activos
   (443 en total).
3. Ejecutar en Leonardo los **seis casos y H7** con el wheel vigente `c95c9707…` y comparar con las
   políticas fijadas (`atol=1e-6`, `rtol=1e-5`). Hasta entonces el cierre global está deliberadamente
   rechazado.
4. Corregir la ficha de MOXMIX y añadir rechazo instrumental en la admisión humana.
5. Declarar el alcance «por conectividad / estereoquímica no resuelta» en la unión EC50, o abstenerse.
6. Unificar la semántica de evidencia (observation/GOLD/SILVER/BRONZE) y poner un contrato único de
   origen, unidad, evidencia y permisos.
7. Adjuntar una errata estructurada a los resultados sellados de HNB16/HNB22 antes de que un consumidor
   automático los lea.
8. Reconciliar los **tres juegos distintos de «pilares»** (Master Spec §2, directiva del 28-nov, nueve
   sistemas del Blueprint): ningún documento en disco los concilia.
9. Medir una pregunta monomolecular y una de mezclas con **datos independientes y predicción congelada
   antes de medir**; es el único salto de evidencia que queda.
10. Inventariar qué es regenerable antes de liberar disco, y definir una unidad de recuperación con
    prueba de restauración.
11. 279 ramas locales, 20 worktrees y cinco tags científicos solo locales sin registro de contenido.
12. El catálogo M131-M280 que cita la Master Spec §6.5 (150 nombres) no está en ningún archivo.

---

## 6. Qué no he leído y por qué

- **Los ~2.240 documentos duplicados exactos** (mismo SHA-256 que otro ya leído): se descartaron a
  propósito.
- **La mitad 2** del reparto (líneas pares), que lee otro agente.
- **Código fuente** (10.047 `.py`), registros (194 `.log`), 9.854 JSON, 2.055 parquet, 485 CSV,
  checkpoints `.pt`/`.npz`/`.joblib`: solo se miraron propósito y resúmenes de resultados. Dentro de la
  zona hay 4,43 GB de esta clase, sobre todo en
  `.../qui/work/publication-handoff-final-20261203` (1.787 MB), `.../qui/work/olfucktory-validation`
  (1.354 MB) y `.../qui/work/publication-tests` (603 MB).
- **Los 272 ficheros de `olfucktory/spec_v1.4.0/tasks/evidence`** y los cinco markdown grandes de
  `spec_v1.4.0/markdown` (02_TECHNICAL_ARCHITECTURE 66 KB, 09_OBSERVABLE_MEASURES 60 KB,
  11_UNIVERSAL_DATA_ACQUISITION 67 KB): vistos por índice, no leídos enteros; son especificación
  anterior (2-nov) y no estado medido.
- **Las 27 peticiones de derechos** (`olfucktory/rights_evidence/peticiones/*.md`, Arctander,
  Dravnieks/ASTM, FlavorDB, FooDB, Leffingwell, Pherobase, SuperScent…): leído el índice; son borradores
  de solicitud de licencia, no resultados.
- **Material de terceros descargado** (apartado 1): se declara su existencia y no se usa como hallazgo.
- **Nada de `auth.json`, `.env`, credenciales ni claves**: no se abrió ninguno y no aparece ninguno en
  el inventario de documentos de la zona.
- **Los 40,5 MB de `swiftcache` del 3-dic**: caché de compilación, sin contenido redactado.

---

## 7. Nota de método

No se ha modificado, movido, borrado ni ejecutado nada de `/Users/xavimartinezcontero/Documents/Codex`,
`~/.codex` ni `~/Desktop`. Todo lo escrito está en esta carpeta
(`.../agentes/codex_dic_a1/INFORME.md`) y los temporales en el bloc de notas de la sesión. Las cifras
marcadas «demostrado (comprobado por mí)» se releyeron contra los JSON/CSV incluidos: métricas HNB08,
MolOR 6.329×378/201, Foundation (TabICL/TabDPT/MITRA), 196 pares de HNB09 (31+73+92), 523 filas y 36
columnas de la matriz, y 542 archivos / 120.419.373 bytes del índice mínimo de evidencias. Todas
cuadraron con lo que dicen los informes.
