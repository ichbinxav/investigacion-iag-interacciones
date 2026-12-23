# Informe: /Users/xavimartinezcontero/Documents/Codex, carpetas 2026-11-02 a 2026-11-05

Agente: codex_nov_a. Fecha de lectura: 23 de diciembre de 2026. Todo en modo solo lectura: no se modificó, movió ni ejecutó nada de /Users/xavimartinezcontero/Documents/Codex.

## 1. Resumen en una línea

Estas cuatro carpetas son **un único proyecto: OLFUCKTORY** (olfacción computacional, dentro del paraguas GENESIS), con cuatro frentes: (a) auditoría de disco y de fuentes/derechos, (b) consolidación de una biblioteca de datos olfativos, (c) infraestructura de agentes y modelos locales/HPC (LM Studio + Leonardo/CINECA), y (d) **dos pilotos científicos H5 "aprendizaje bayesiano anclado en calidad", ambos con resultado negativo y bien documentado**. No hay nada de WeightLab, Interacciones, AQUA, TRACE ni CAMBRA como proyecto propio (CAMBRA solo aparece como correo/OneDrive del usuario).

## 2. Inventario

Barrido con SHA-256, excluyendo node_modules, site-packages, .git, .venv, venv, \_\_pycache\_\_ y cachés:

- **5.496 archivos, 5.958 MB** (5,96 GB) en las cuatro carpetas.
- **4.824 hashes únicos** → ~672 archivos son duplicados exactos (sobre todo los `foundation/*.txt` de 11-03 R-2 recopiados en 11-03 R-4, y el informe de calidad de 11-05 R-4).
- 19 directorios saltados por ser dependencias/cachés (node_modules de 5 chats, venv311, pycache311, .pytest_cache, dos .git de snapshots).
- Extensiones: 2.280 .json, 1.279 .csv, 433 .png, 339 .py, 303 .pyc, 113 .npz, 99 .txt, 86 .mat, 74 .xlsx, 70 .parquet, 40 .md, 9 .pdf, 8 .html, 7 .zip.
- **No apareció ningún auth.json, .env, credencial ni clave privada** en el barrido (sí hay `work/ssh/*.pub` y una clave de túnel mencionada en texto, no leída).

Estructura por carpeta (los nombres largos `referenced-chatgpt-conversation-this-is-an[-N]` se abrevian `R`, `R-2`…):

| Carpeta | Tamaño en disco | Contenido |
|---|---|---|
| `2026-11-02/R` | 100 MB | Auditoría del almacenamiento del Mac (lectura + limpieza autorizada) |
| `2026-11-02/R-2` | 1,6 GB | Traducción/consolidación de ~82 tablas de la biblioteca a Excel/CSV/TXT |
| `2026-11-02/R-3` | 12 KB | Informe de recuperación de datos olfativos (OlfactionBase/TGSC/Leffingwell) |
| `2026-11-02/R-4` | 259 MB | Base molecular consolidada + permisos DREAM/GigaDB + fuentes no comerciales |
| `2026-11-02/R-5` | 724 MB | Copia del repo `olfucktory` (código + ESTADO/VEREDICTOS) y caché de .pyc |
| `2026-11-03/R` | 0 B | vacía |
| `2026-11-03/R-2` | 1,1 GB | Auditoría técnica OLFUCKTORY + visión/plan V2 + biblioteca `library_excel` (datos de terceros) + cliente CINECA |
| `2026-11-03/R-3` | 2,7 MB | Inventario de 110 fuentes con estado de permisos (Excel/CSV) |
| `2026-11-03/R-4` | 584 MB | LM Studio local + agente OLFUCKTORY (server.mjs) + bundle OpenHands para Leonardo + copia del proyecto |
| `2026-11-03/R-5` | 1,3 GB | Handoff a LM Studio, puente Leonardo, plugins LM Studio, cuarentena de referencias, zip de datos completos (1,12 GB) |
| `2026-11-04/*` (4 carpetas) | **0 B** | vacías: `ayudame-con-esto-ebrains-search-kg`, `bus`, `new-chat`, `new-chat-2` |
| `2026-11-05/R` | 26 MB | Auditoría del repositorio y del suplemento de Hou et al. 2026 (umbrales de olor) + derechos + correo a Zhou |
| `2026-11-05/R-2` | 0 B | vacía |
| `2026-11-05/R-3` | 599 MB | **Piloto H5 nº1** (A/B/C/D/A0 sobre las tres particiones del banco) |
| `2026-11-05/R-4` | 110 MB | **Piloto H5 nº2** (ancla Jones + 10 estudios externos) |

Rutas exactas: todo cuelga de `/Users/xavimartinezcontero/Documents/Codex/<fecha>/referenced-chatgpt-conversation-this-is-an[-N]/{work,outputs}/`.

## 3. Lo leído entero, lo hojeado y lo no leído

**Leídos enteros** (informes finales, traspasos, protocolos, auditorías):
- `2026-11-02/R/outputs/auditoria-almacenamiento.md` (parcial: 120 de ~400 líneas; el resto es anexo de rutas)
- `2026-11-02/R-3/outputs/informe_recuperacion_olfativa.md`
- `2026-11-03/R-2/outputs/OLFUCKTORY_auditoria_2026-11-03.txt`
- `2026-11-03/R-2/outputs/OLFUCKTORY_vision_y_plan_integrados_v2.txt` (48 KB; incluye README, PLAN_TRANSVERSAL y AI_ORCHESTRATOR)
- `2026-11-03/R-2/outputs/OLFUCKTORY_preparacion_software_y_datos_2026-11-03.txt`
- `2026-11-03/R-3/outputs/inventario_olfucktory/Resumen_OLFUCKTORY.txt`
- `2026-11-03/R-4/outputs/olfucktory-agent/project/.agent-context/HANDOFF_PAUSA_2026-11-03.md` y `RELEVO_CLAUDE_2026-11-03.txt`
- `2026-11-03/R-4/outputs/olfucktory-agent/project/olfucktory/VEREDICTOS.md` y `AUDITORIA_MEZCLAS.md`
- `2026-11-03/R-4/outputs/{CHAT-LOCAL-LISTO.txt, leonardo-openhands/ACCESO.txt}`
- `2026-11-03/R-5/outputs/Handoff-GENESIS-LMStudio-2026-11-03.txt`
- `2026-11-05/R/outputs/{LEEME_PAQUETE.txt, repository/LEEME_AUDITORIA.txt, rights/informe_fuentes_y_derechos.txt, correo_zhou_enviado.txt}`
- `2026-11-05/R-3/outputs/h5/{INFORME_H5.txt, numerical_adendum.txt, seleccion_ancla.txt (parcial)}`
- `2026-11-05/R-4/outputs/h5/{informe_H5.txt, revision_numerica.txt}`

**Hojeados** (propósito + resúmenes de resultados): `ESTADO.md` (241 líneas, leídas 60), `ARQUITECTURA_CEREBRO.md` (índice), `README_OLFUCKTORY.md`, manifiestos y JSON de conteos, CSV de métricas y poblaciones.

**No leído, y por qué**:
- ZIP grandes: `2026-11-03/R-5/outputs/OLFUCKTORY_datos_completos.zip` (1,12 GB), `2026-11-05/R-3/outputs/H5_OLFUCKTORY_prueba_reproducible.zip` (226 MB), `2026-11-05/R-4/outputs/OLFUCKTORY_H5_20261105_reproducible.zip` (19,9 MB), `auditoria_OLFUCKTORY_completa.zip` (1,8 MB), `Tablas_txt.zip`, `rawdata.zip`, `Tablas_CSV_y_resumen.zip`. No se descomprimieron: el disco tiene ~730 MB libres.
- `2026-11-03/R-4/outputs/LM-Studio-0.4.28-2-arm64.dmg` (572 MB): instalador de terceros.
- `2026-11-03/R-2/outputs/Biblioteca_datos.xlsx` (335 MB), `2026-11-02/R-2/outputs/{Tablas_es.xlsx 23 MB, Tablas_originales.xlsx 24 MB, tablas_csv_unidas.csv 128 MB, Tablas_es.txt 36 MB}`: son la propia biblioteca traducida; se leyó su manifiesto (82 tablas) en vez del contenido.
- 113 .npz de posteriores, 70 .parquet y los 433 .png (previews/montajes): binarios de resultado, resumidos vía CSV/JSON.
- 303 .pyc y los dos árboles de caché de `2026-11-02/R-5/work/pycache*`.
- Los 1.725 JSON de `2026-11-03/R-5/work/quarantine/leibniz_refs/`: raspado de referencias de terceros.

**Material descargado de terceros (está, no es trabajo propio)**: `2026-11-03/R-2/work/library_excel/raw/` (~60 datasets estilo Pyrfume: PDFs de suplementos de Ahmed 2018, Haddad 2008, Snitz 2013, Weiss 2012, Leffingwell, la encuesta National Geographic 1986, 868 CSV de Leon, 86 .mat de Chae/Iurilli/Burton, notebooks de Pyrfume); `2026-11-05/R/work/paper_audit/*.html` (Nature/PMC del artículo de Hou y 5 referencias); `2026-11-05/R/work/additional_sources/es4c01763_si_001.pdf`; `2026-11-02/R-4/work/dream_permisos/rawdata.zip` + readme (GigaDB 100384, DREAM 2015); `2026-11-03/R-5/work/quarantine/leibniz-page.html`.

## 4. Hallazgos con cifra

Etiquetas: **[DEM]** demostrado con control/intervalo en el propio material; **[MED]** medido/contado y comprobable en los archivos entregados; **[COM]** solo comunicado (de otro chat, del usuario o de un tercero).

### 4.1 Piloto H5 nº1 — `2026-11-05/R-3/outputs/h5/` (tres particiones, 5 modelos)

| Hecho | Cifra | Etiqueta |
|---|---|---|
| Banco congelado | 348.637 mediciones; 84.284 entrenables de agonismo = 9.479 positivas + 74.805 negativas explícitas; 264.353 no convertidas | **[MED]** verificado por mí: `h5/data_audit.json` y suma de `study_inventory_measurements.csv` (100 estudios) dan exactamente esas cifras |
| Celdas de examen | molécula nueva 13.636 (2/51 estudios evaluables); receptor nuevo 15.994 (3/46); estudio retirado 22.428 (1/1) | **[MED]** `final_evaluation/summary.csv` |
| AUC macro por estudio, modelo A (receta vigente) | 0,7707 / 0,7331 / 0,6049 en las tres particiones | **[MED]** coincide con summary.csv |
| H5 (B, C, D) **no mejora** AUC frente a A | Todas las diferencias D−A negativas; los tres IC de D−A0 incluyen cero (p. ej. molécula nueva D−A = −0,2528 [−0,4807, −0,0417]) | **[DEM]** diferencias emparejadas con 2.000 remuestreos estudio→molécula |
| D sí mejora precisión probabilística en 2 de 3 particiones | Receptor nuevo Brier −0,01682 [−0,0565, −0,0037] y log-loss −0,04902 [−0,1638, −0,0113]; estudio retirado Brier −0,00239 [−0,0044, −0,0006] | **[DEM]** aunque ECE es inconcluyente en las tres |
| Reproducibilidad numérica | Error máximo frente a integración 1-D 5,40e-11; segunda ejecución completa con desacuerdo 2,64e-14 en probabilidades | **[MED]** |
| Biblioteca local consultada en lectura | `library_final8d_mac.duckdb`: 5.268.058.112 bytes, 375 tablas, 2.943.602 observaciones, 579 fuentes | **[MED]** `h5/data_audit.json` |
| Fragilidad declarada | 2, 3 y 1 estudios evaluables; p mínima posible de prueba de signos 0,500 / 0,250 / 1,000 | **[MED]** autocrítica explícita del propio informe |

### 4.2 Piloto H5 nº2 — `2026-11-05/R-4/outputs/h5/` (ancla Jones + 10 externos)

| Hecho | Cifra | Etiqueta |
|---|---|---|
| Ancla Jones 2019 | núcleo 17.117 mediciones (101+/17.016−) → 5.708 celdas (84/5.624); piloto final **4.317 celdas: 72 positivas, 4.245 negativas, 112 moléculas, 39 receptores** | **[MED]** verificado: `results/model_counts.csv` y `results/evaluation_population.csv` |
| Rúbrica de calidad /100 | Jones 82,29; Guo 2021 67,10; Mainland 2015 63,41; … Noe 2017 43,25. Primero también con pesos iguales (76,58) | **[MED]** juicio documental, no escala validada |
| Evaluación externa | 10 estudios, **2.142 celdas = 137 positivas + 2.005 negativas** | **[MED]** verificado sumando `model_counts.csv` |
| AUC externo | A 0,600 [0,488; 0,681] · B 0,526 · C 0,598 · D 0,561 | **[MED]** `metrics_macro_clustered.csv`, coincide con el informe |
| H5 no mejora discriminación | C−A = −0,0028 [−0,0693; 0,0612]; D−A = −0,0398 [−0,0905; 0,0189] | **[DEM]** |
| Señal parcial de D | log-loss D−A = −0,0628 [−0,1436; −0,0137], pero Brier D−A = −0,00392 [−0,0134; 0,0019] → no se afirma mejor calibración | **[DEM]** |
| Límite decisivo | **0 estudios externos** cumplen el umbral de ≥30 positivos y ≥30 negativos en una misma lectura; los 10 usados son de ≥5/5 | **[MED]** |
| Esfuerzo de cómputo | 676 ajustes, 25.836 predicciones (4 × 6.459 celdas), todos convergidos; 423/423 comprobaciones independientes superadas | **[MED]** `results/completion.json` verificado |
| Decisión | No promover H5 ni sustituir modelos congelados; conservar Jones como ancla operativa | **[MED]** |

### 4.3 Auditoría del repositorio de Hou et al. 2026 — `2026-11-05/R/outputs/`

| Hecho | Cifra | Etiqueta |
|---|---|---|
| Tablas del suplemento | S1 1.003 filas, S2 189 (177 externas + 12 prospectivas), S3 102, S4 1.282, S5 279 | **[MED]** contadas por mí con csv: coinciden exactamente |
| Procedencia primaria | **0 de 1.003** filas tienen referencia experimental primaria, página, unidades originales o asignación individual a Van Gemert/ref.43/ref.44 | **[MED]** `compound_provenance_1003.csv` (1.003 filas, 34 columnas) |
| Fórmula pT | pT = 3 − log10(ODT en mg/L); verificada en las 1.003 filas con discrepancia máxima 5,33e-15 | **[MED]** |
| Anomalías | 3 medias geométricas fuera de su intervalo mín–máx; 13 desviaciones fuera de cotas matemáticas; 5 IC95 de S2 que no contienen su estimación; 41 CAS vacíos y 4 con dígito de control inválido; 81 avisos en `data_quality_issues.csv` | **[MED]** verificado el recuento de 81 filas |
| Historial | 42 commits; 289 umbrales cambiaron el 29 de mayo; 187/189 pT de S2 y 102/102 de S3 cambian más que el redondeo | **[MED]** |
| Reconciliación con el editor | 79.101 celdas de S4 difieren solo por precisión; 39 difieren menos de 5e-10 | **[MED]** |
| Derechos | MIT en LICENSE no acredita derechos sobre Van Gemert ni editoriales; artículo CC BY-NC-ND 4.0. β-damascenona: S1 = 0,0044 mg/L frente a 2 ng/L de Buttery 1990 → factor 2.200 | **[MED]** discrepancia calculada, no corregida |
| Van Gemert 2011 | ISBN 9789081089401, 486 páginas; ~1.790 compuestos en aire, 1.860 en agua, 760 en otros medios | **[COM]** descripción comercial de Leffingwell |
| Acción externa | Correo enviado el 05-11-2026 15:17 CET a `zlzhou@jiangnan.edu.cn` pidiendo los registros anonimizados por participante/ensayo/dilución de los 12 compuestos prospectivos; verificado en Enviados | **[MED]** `correo_zhou_enviado.txt` |

### 4.4 Estado científico de OLFUCKTORY (ESTADO.md / VEREDICTOS.md / AUDITORIA_MEZCLAS.md, 1–2 nov)

| Hecho | Cifra | Etiqueta |
|---|---|---|
| Biblioteca | 32.727 moléculas; **8.018 con olor descrito** sin duplicados (2.965 con licencia abierta); 7.798 con etiqueta huele/no huele (1.701 inodoras); 108.022 medidas receptor–molécula (56.549 sí/no M2OR + 51.473 continuas de Mainland); 2.232 estructuras AlphaFold | **[MED]** medido en la máquina, no reverificado por mí (la .duckdb está fuera de mi zona) |
| Auditoría del 3-nov sobre otra copia | 107.257 moléculas, 934.533 observaciones, 98.908 predicciones, 66 fuentes, 3.096 receptores | **[MED]** mismo caso |
| Dosis aporta | AUC sin dosis 0,710 → con dosis 0,731 [0,716–0,744] sobre 32.742 medidas; dosis sola 0,541 | **[DEM]** |
| Potencia (EC50) | molécula+receptor r = 0,332, error 0,879 órdenes; aporte del receptor +0,076 [0,035; 0,116] en el 100 % de 2.000 remuestreos. Error residual: factor ~7,6 en concentración | **[DEM]** |
| Volatilidad ayuda al detector «¿huele?» | AUC 0,925 → 0,940 en 3.533 moléculas, diferencia pareada +0,0155 [+0,008; +0,024] | **[DEM]** único positivo claro del proyecto a esa fecha |
| La capa del receptor no funciona | 5 intentos, 5 fracasos: `nose.py` pan-receptor 0,7436 vs control solo-molécula 0,7728; `nose_v2` aporte del receptor −0,0126 [−0,0502; 0,0223]; bolsillo 0,7557 vs 0,7858 | **[DEM]** |
| Techo humano | dos paneles independientes coinciden 0,748 de AUC mediana (54 moléculas, 22 ejes); el modelo va a 0,625 → captura el 47 % | **[MED]** |
| Mezclas | base congelada de **10.659.961 mezclas** sin proporciones ni concentraciones (`proportions_present: false`); ponderar por intensidad no mejora (Snitz 0,6883 → 0,6884); cobertura de intensidad 42/360, 21/182 y 1/264 pares | **[DEM]** el negativo está medido |
| Fugas y errores propios corregidos | `brain_v2` tenía fuga total (73/73 moléculas de test en entrenamiento → 6 supervivientes); el titular de `brain.py` era un indicador de panel que correlaciona −0,9535 con «cálido»; Bushdid pasó de 80 a 264 pares al dejar de leer el relleno `0` como molécula | **[DEM]** |
| Misiones | Misión 22: 4 de 17 ejes sobreviven FDR; Misión 48: con 60 semillas el active learning pierde contra el azar (el 96 % anterior era ruido); Misión 34: 9 ejes mejoran y 215 empeoran de 792 | **[COM]** vienen del handoff de Claude, no reproducidas en estas carpetas |
| Docking | cribado cerrado: cross-docking 2/7; Vina rho −0,2505 vs peso molecular −0,2279, ninguna significativa. Redocking 6/7 <1 Å es autoacoplamiento | **[COM]**/[DEM] según el documento: el número es de Claude, el razonamiento se conserva |
| Ingestas del 3-nov | QM9 129.853 moléculas / 519.412 predicciones SILVER; LOTUS 578.587 pares / 226.013 moléculas; ChEBI 65.108 enriquecidas + 123.098 nuevas; Rhea 34.584 reacciones; Odeuropa 3.567 aristas; BRENDA 1.447 contextos; gnomAD 355 variantes LoF; DANDI 000785 184.761 observaciones, 61/61 NWB | **[COM]** ninguna commiteada en git a esa fecha |

### 4.5 Infraestructura y derechos

| Hecho | Cifra | Etiqueta |
|---|---|---|
| Limpieza del Mac del 2-nov | 30,1 GB retirados (30,074 GB de borrados completos + 0,047 GB de caché npm); libre 11,090 GB → 39,581 GB, neto medido 28,491 GB; a la verificación 37,929 GB | **[MED]** `registro-limpieza.json` verificado (bytes exactos) |
| Reparto inicial | `.codex` 87,976 GB; conjunto Codex 112,840 GB sumando 8 raíces; genesis-discovery 23,231 GB; 131,466 GB del volumen sin conciliar (zonas protegidas, contabilidad APFS) | **[MED]** |
| Protegido | 8 modelos GGUF de ai-venture-factory (35,888 GB), sesiones de Codex (16,267 GB), `thread_history_1.sqlite` (3,557 GB), OneDrive-CambraGlobalSASU/OLFUCKTORY-datos | **[MED]** |
| Inventario de fuentes | 110 posiciones, 91 grupos, 82 acciones (verificado: 110 y 82 filas en los CSV). 39 abiertas con condiciones, 6 solo no comercial, 10 pendientes, 12 restringidas, 43 por registro | **[MED]** |
| Estados de derechos en el banco H5 | internal_research_only 73.033 mediciones; admisible_con_atribucion 5.532; admisible 5.307; non_commercial_no_derivatives 410 | **[MED]** `data_audit.json` |
| Fuera por restricción expresa | GoodScents (prohíbe entrenar IA), Leffingwell, Arctander, Dravnieks, Sisson 2024, NIST WebBook (`ai-train=no` en robots.txt), Dortmund Data Bank | **[MED]** |
| DREAM 2015 / GigaDB 100384 | CC0-1.0; 476 moléculas (338 train / 69 leaderboard / 69 test), 17.934 perfiles agregados; LBs1 vs LBs2 delta máxima 4,9e-05 sobre 1.449 comparaciones | **[MED]** |
| Modelo local | Qwen2.5-Coder-7B-Instruct-abliterated Q4_K_M, 4,68 GB, SHA-256 verificado contra Hugging Face, contexto 8192, 9,31 tokens/s en una prueba corta | **[MED]** |
| Leonardo/CINECA | proyecto AIFAC_P02_1714, usuario xmartine; cola del 3-nov: 63441860 PENDING (8 GPU, 24 h solicitadas, tope 192 GPU-horas), 63441802 y 63444278 RUNNING, 435 tareas docking_massive; 4×A100 64 GiB por nodo | **[MED]** lectura de cola, no reverificable hoy |
| SPICE 2.0.1 | 37.479.271.148 bytes, CC0, checksum verificado en Leonardo | **[MED]** |
| Base molecular consolidada (11-02 R-4) | 643 moléculas, 1.396 columnas, 643 claves únicas | **[MED]** `final_counts.json` |
| Biblioteca traducida (11-02 R-2) | 82 tablas (manifest.json), de 3 a 4.627 filas y hasta 147 columnas | **[MED]** |

## 5. Contraste con el trabajo ya recogido (WeightLab / Interacciones)

Búsqueda con grep en las cuatro carpetas por `weightlab`, `weight lab`, `interacciones de pesos`, `4 bits`, `exl3`, `cifar10h`, `cognition_zero`: **cero coincidencias reales** (la única fue el README de `ajv-formats` dentro de node_modules).

**Conclusión: NUEVO respecto a `AUDITORIA_WEIGHTLAB.md` y `MATRIZ_INTERACCIONES.csv`, pero de otro dominio.** Nada de esta zona contradice ni duplica esos dos archivos; tampoco los complementa. Si en la matriz de interacciones existe alguna entrada sobre OLFUCKTORY, no proviene de aquí.

## 6. Señales desfavorables / incómodas (hay que decirlas)

1. **H5 falló dos veces el mismo día, con dos diseños distintos.** Ninguno demuestra mejora de AUC; la única señal favorable (log-loss de D) no se sostiene en Brier ni en ECE.
2. **El cuello de botella está declarado y no es computacional: faltan mediciones.** Dos vías independientes (arquitecturas de receptor y representaciones químicas preentrenadas) dan el mismo negativo.
3. **0 estudios externos** con ≥30 positivos y ≥30 negativos en una misma lectura. Los exámenes finales tienen 1, 2 y 3 estudios evaluables: cualquier conclusión poblacional es frágil por construcción.
4. **Los exámenes finales ya se usaron antes por el proyecto**: el piloto de 11-05 R-3 se declara exploratorio, y el de R-4 avisa de que sus resultados no podrán presentarse como confirmación intacta en S5/S6.
5. **Contradicción de licencias sin resolver**: `nose.py` registra `aportado:leffingwell`/`arctander`/`dravnieks` en `library_sources` de un modelo ya entrenado, mientras `provenance.py` los lista como EXCLUDED. El usuario pidió expresamente no tocarlo.
6. **La cadena de procedencia de los 1.003 umbrales de Hou no existe públicamente**; MIT no cubre los derechos de terceros y el artículo es CC BY-NC-ND. No hay base acreditada para uso comercial.
7. **GoodScents prohíbe entrenar IA y NIST declara `ai-train=no`**: cualquier modelo entrenado con el nivel `internal_research_only` (73.033 mediciones del banco H5) es solo para investigación interna.
8. **Seis afirmaciones del proyecto resultaron falsas y todas aparecieron "en la costura" entre dos piezas** (dos numeraciones de residuo, dos escalas de panel, dos vocabularios, dos niveles de derechos). Los módulos estaban bien; juntarlos era el fallo.
9. **Nada de las ingestas del 3-nov estaba commiteado** y el handoff de Claude admite que la auditoría final de las 50 misiones quedó sin entregar.
10. **`var/pgdata` (~93 MB)** quedó como decisión pendiente del usuario: parece un directorio real de PostgreSQL, no una copia, y no se confirmó respaldo.
11. **Fase 3 MD con membrana (job 63422783) falló en 3 segundos** y no se diagnosticó; el relevo corrige expresamente a quien la daba por "en producción".
12. **Duplicación real de trabajo**: `foundation/*.txt` de 11-03 R-2 está recopiado byte a byte dentro de 11-03 R-4, y el informe de calidad de 11-05 R-4 existe por duplicado en `work/` y `outputs/`.
13. **Comparación con Osmo**: las cifras de Osmo (5 M de anotaciones, 250.000 muestras, 8.000 moléculas sintetizadas, 3.000 M mapeadas) son **[COM]** de su propia web; el documento avisa de que comparar con el POM publicado no autoriza a decir que se ha superado su producto actual.
14. **Dos chats (11-05 R-3 y R-4) trabajaron el mismo H5 en paralelo** sobre bancos y ancla parcialmente distintos, con resultados que no son comparables entre sí (AUC 0,60 externo vs 0,60–0,77 por partición): no se consolidó un único veredicto H5.
15. **Discrepancia de ensayo en Jones 2019**: el export etiqueta luciferasa mientras el artículo describe lectura de ARN con códigos de barras. Se documenta, no se resuelve.

## 7. Pendientes dejados por escrito en esta zona

1. Decidir `var/pgdata` (borrar o respaldar) — nunca resuelto aquí.
2. Revisar y commitear las ingestas cerradas del 3-nov (QM9, LOTUS, ChEBI, Rhea, BRENDA, gnomAD, Allen, Odeuropa).
3. Entregar la auditoría final de las 50 misiones (prometida, no entregada).
4. Diagnosticar el fallo de MD con membrana (8F76, job 63422783).
5. Confirmar si MolOR OR8D (job 63427188/63441802) aprende de verdad; quedan OR2M, OR2W, OR1M, OR5K.
6. Resolver la contradicción de licencias Leffingwell/Arctander/Dravnieks (solo si el usuario lo pide).
7. Conseguir estudios externos con ambas clases y QC recuperable: es el requisito que H5 nº2 deja como condición para reabrir la hipótesis.
8. Recuperar la columna de procedencia que Pyrfume elimina en `sharma_2021a` antes de aprobar esos descriptores.
9. Respuesta pendiente de Zhou (Jiangnan) sobre los registros por participante de los 12 compuestos prospectivos.
10. Convertir a número presión de vapor y punto de ebullición de PubChem (362 y 837 de las 1.374 moléculas de benchmark) y validar contra las 401 intensidades medidas de Ravia.
11. Las 1.430.000 valoraciones individuales de Keller siguen en disco sin ingerir.
12. Antagonismo: la biblioteca tiene 0 filas; entrarían ~86 (ChEMBL 62 + Kanemaki 24). Pfister 2020 (~8.000 pares) está fuera por ND.
13. Haag 2021 (CC BY, 2.848 pares, 389 genes OR humanos) con el cribado completo: la hipótesis barata que explicaría los cinco fracasos de la capa de receptor.
14. Verificar permisos efectivos de control de pantalla desde LM Studio tras el cambio de macOS.
15. OpenHands/router de dos modelos en Leonardo: descargado y configurado, **no verificado sirviendo**.

## 8. Nota de método

- Todos los conteos de archivos y hashes los calculé yo con `/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -I`.
- Comprobé contra los datos entregados estas cifras clave: S1/S2/S3/S4/S5 de Hou (1.003/189/102/1.282/279), las 110 y 82 filas del inventario de fuentes, el banco H5 (348.637 / 84.284 / 9.479 / 74.805, sumando además las 100 filas de `study_inventory_measurements.csv`), el ancla Jones (4.317 celdas 72/4.245), la población externa (2.142 celdas 137/2.005), los AUC de ambos pilotos contra `metrics_macro_clustered.csv` y `final_evaluation/summary.csv`, y los bytes de la limpieza de disco. Todas coinciden con lo que afirman los informes.
- No se contactó ninguna red, no se descomprimió ningún ZIP y no se escribió nada fuera de esta carpeta.
