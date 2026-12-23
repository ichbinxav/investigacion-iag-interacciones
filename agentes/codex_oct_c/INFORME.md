# Informe · Codex octubre C (carpetas 2026-10-10 a 2026-10-28)

Agente: codex_oct_c. Fecha del trabajo: 23 de diciembre de 2026.
Zona asignada: `/Users/xavimartinezcontero/Documents/Codex/` carpetas con fecha entre 2026-10-10 y 2026-10-28, solo lectura.
Carpetas que existen realmente en ese tramo: **2026-10-17, 2026-10-18, 2026-10-19, 2026-10-21, 2026-10-28**. No existen carpetas 2026-10-10 a 2026-10-16 ni 2026-10-20 (`2026-10-20` ni aparece; `2026-10-21` existe y solo contiene `work/`). Las carpetas 2026-10-04, 2026-10-08, 2026-10-09 y 2026-10-29 quedan fuera de mi tramo y no se han leído.

No he modificado, movido ni borrado nada. No he ejecutado ningún script del usuario. No he abierto `auth.json`, `.env`, credenciales ni claves. No he usado red.

---

## 1. Inventario (sin node_modules, site-packages, .git, .venv ni cachés)

Recuento por SHA-256: **3.843 archivos, 1,67 GB en total; 3.114 archivos únicos, 1,28 GB**. Es decir, **729 archivos duplicados exactos = 394 MB recuperables** sin perder información.

| Carpeta (relativa a /Users/xavimartinezcontero/Documents/Codex) | Archivos únicos | Tamaño único | Contenido |
|---|---|---|---|
| 2026-10-17/referenced-chatgpt-conversation-this-is-an/outputs + work | 20 | 61,0 MB | CAMBRA · kit de campañas ChatGPT Ads París (PDF de prueba, ZIP, 4 creatividades PNG) |
| 2026-10-17/referenced-chatgpt-conversation-this-is-an-2/outputs + work | 52 | 9,0 MB | Auditoría CAMBRA + Brain, limpieza de rendimiento, presupuesto Apify, piloto brain-apify, copia de seguridad JSON |
| 2026-10-18/referenced-chatgpt-conversation-this-is-an/outputs + work | 112 | 28,7 MB | Auditoría CAMBRA y plan de integración social (SHARE / SOCIAL RADAR): 2 DOCX, prompt maestro, renders PDF/PNG |
| 2026-10-19/investiga-si-podemos-dise-ar-desde-2 | 129 | 30,1 MB | SLEEP8 · primer cribado químico SIK3 (24 estructuras propuestas, docking Vina, informe HTML) |
| 2026-10-19/referenced-chatgpt-conversation-this-is-an-2/outputs + work | 2.425 | 671,8 MB | SLEEP ENGINE / SIK3: 9 informes PDF, reanálisis fosfoproteómico, docking + dinámica molecular, ADMET, paquetes reproducibles ZIP |
| 2026-10-19/referenced-chatgpt-conversation-this-is-an/outputs + work | 19 | 6,1 MB | SLEEP ENGINE · prompt maestro «Sleep Need Reduction» (DOCX + TXT + referencias) |
| 2026-10-21/referenced-chatgpt-conversation-this-is-an/work | 5 | 323,9 MB | Nota «Contexto de financiación» (videojuego/GENESIS) + **descarga VSCode-darwin-arm64.zip de 324 MB** |
| 2026-10-28/referenced-chatgpt-conversation-this-is-an/outputs + work | 352 | 145,6 MB | Monsieur Vénus · dossier cinematográfico y tratamiento, tres versiones (DOCX/PDF/ZIP de recursos) |

Basura clara y recuperable en disco:

| Qué | Ruta | Tamaño |
|---|---|---|
| Instalador de VSCode descargado | `/Users/xavimartinezcontero/Documents/Codex/2026-10-21/referenced-chatgpt-conversation-this-is-an/work/downloads/VSCode-darwin-arm64.zip` | 324 MB |
| Suplemento PNAS sd02.xlsx repetido 4 veces (3 copias sobran) | `.../2026-10-19/referenced-chatgpt-conversation-this-is-an-2/work/{phosphoproteomics,reproduction_check/SIK3_reproducible,wt_ny_package_check/SIK3_WT_N783Y_reproducible}/raw/pnas.2500356122.sd02.xlsx` y `outputs/SIK3_reproducible/...` | 26 MB × 3 |
| `TableS2.xlsx` de Wang 2018 (artículo de terceros) | `.../2026-10-19/referenced-chatgpt-conversation-this-is-an-2/work/wt_n783y_compare/wang/data/TableS2.xlsx` | 148 MB |
| Librerías Python copiadas dentro del proyecto (`vendor/`: numpy, matplotlib, fontTools…) | `.../2026-10-19/referenced-chatgpt-conversation-this-is-an-2/work/structure_analysis/vendor/` | ~60 MB, 800+ archivos |
| Renders intermedios del mismo PDF (7 carpetas `render*` de CAMBRA, 8 de Monsieur Vénus), páginas PNG idénticas por SHA-256 | `2026-10-18/.../work/render*`, `2026-10-28/.../work/render*` | 118 MB de duplicados |

Material de terceros descargado (artículos y suplementos ajenos, **no borrar sin mirar: son las fuentes de los análisis, pero no son obra del usuario**): `paper_audit/pnas.2500356122.sapp.pdf`, `phosphoproteomics/article.html` y `supplementaryFiles.zip`, `wt_n783y_compare/raw/mujahid2017.html`, `raw/patent_WO2020239658A1.html` (1,4 MB), `wang/data/wang2018.html`, `structure_compare/data/oster_mmc1.pdf` y `oster_supplements.zip`, estructuras PDB `8R4O/8R4Q/8R4U/8R4V`, modelo AlphaFold `AF-Q9Y2K2-F1-model_v6.pdb`.

---

## 2. Proyectos encontrados en mi zona

Mi tramo **no contiene nada de WeightLab, Interacciones, OLFUCKTORY, AQUA ni TRACE**. Lo que hay es:

1. **CAMBRA™ + CAMBRA BRAIN** (17–18 oct): app de descubrimiento cultural de París y su «cerebro» editorial en Base44; auditoría, limpieza de rendimiento, presupuesto Apify, kit de anuncios y plan de integración social.
2. **SLEEP ENGINE / SIK3** (19 oct): investigación computacional para reducir la necesidad de sueño; auditoría de Chen et al. 2025, reanálisis estadístico propio, cribado químico (SLEEP8 → SX-014), docking, dinámica molecular, ADMET y prompt maestro de investigación.
3. **Videojuego / financiación** (21 oct): un capítulo suelto de un SPEC con ayudas públicas (CNC FAJV, Bpifrance, CDTI NEOTEC, ENISA, ACCIÓ, Europa Creativa MEDIA, EIC) y la decisión de montar OpenCode con Qwen. El resto del SPEC no está en esta carpeta.
4. **Monsieur Vénus** (28 oct): dossier y tratamiento de largometraje, adaptación libre de la novela de Rachilde (1884), ambientada en París 1995; tres versiones entregadas.

---

## 3. Hallazgos con cifras, por proyecto

Etiquetas: **demostrado** = hay archivo de datos o salida de prueba que lo respalda y lo he comprobado; **medido** = medición puntual del propio trabajo (muestra, no garantía); **comunicado** = lo dice el informe y no lo he podido contrastar aquí.

### 3.1 CAMBRA + BRAIN (17–18 de octubre)

Informe principal: `/Users/xavimartinezcontero/Documents/Codex/2026-10-17/referenced-chatgpt-conversation-this-is-an-2/outputs/auditoria-cambra-y-brain-2026-10-18.txt`

| Cifra | Etiqueta | Dónde |
|---|---|---|
| Revisión de tipos de CAMBRA: **50 errores en 14 archivos**; comprobado contando el listado (50 líneas `error TS`, 14 archivos distintos) | demostrado | `.../outputs/cambra-errores-tipos-2026-10-18.txt` |
| Limpieza: **79 archivos sin uso borrados** (17 CAMBRA + 62 Brain) y **51 dependencias** retiradas de Brain; comprobado en el JSON de inventario (`removedFiles` 17 y 62, `removedDependencies` 51) | demostrado | `.../outputs/inventario-limpieza-rendimiento-2026-10-18.json` |
| Pruebas: CAMBRA C152 **1.578 aprobadas**, Brain C150 **2.297 aprobadas** y 5 omitidas, total 3.875; el JSON lo confirma (`validationLatest`) | demostrado | mismo JSON + `auditoria-limpieza-rendimiento-2026-10-18.txt` |
| Fragmento LiveApp de Brain: de **856.523 a 106.242 bytes (≈88 % menos en ese fragmento)**, con el conjunto de fragmentos en ~1,42 MB | medido | `auditoria-limpieza-rendimiento-2026-10-18.txt` |
| Colecciones públicas: mediana **2.004 ms → 1.166 ms (≈42 % menos)** en tres muestras HTTP; Brain publicado **5,8 s → ≈2,6 s**; agenda pública 1.031 ms con 1.042 entradas | medido (muestras puntuales, sin p95) | mismo archivo |
| **181.388.750 microeuros = 181,39 € RESERVADOS** en la fila CambraGoogleUsage de octubre. El propio informe avisa: no demuestra una factura de 181,39 €, exige conciliación | comunicado | `auditoria-cambra-y-brain-2026-10-18.txt` |
| Techo autorizado **150 €/mes con impuestos**; plan Apify Starter 19 USD; tope interno de reservas 15 USD, reparto por fuente que suma **14,90 USD**; uso leído del panel 0,72 USD frente a 19 USD; **cargo Apify encontrado de 22,80 USD sin desglose fiscal certificado** | comunicado | `presupuesto-brain-2026-10-18.txt`, `estado-correcciones-cambra-2026-10-18.txt` |
| Radar: **418 observaciones, 252 análisis, 67 pistas, 55 candidatos a creador, 136 pendientes**; 22 fuentes habilitadas en 15 recolectores; TheFork deshabilitado, Shotgun con HTTP 429 | comunicado (lecturas de pantalla/registro) | `estado-radar-brain-2026-10-18.txt` |
| Agenda: **82 registros con 1.183 entradas brutas** (no 1.183 eventos publicables); **321 planes** en 7 días en la agenda autenticada; **67 lugares importados sin dirección ni coordenadas** | comunicado | `auditoria-cambra-y-brain-2026-10-18.txt` |
| Caducidad dura del piloto: **24 de octubre 00:00 París (2026-10-23T22:00:00Z)** escrita en el código del radar y del puente editorial | comunicado, con referencia de archivo y línea | mismo informe; `brain_audit.txt` B16 |
| Recuperación: exportación real de **3.414 registros de 24 entidades**, reconstruida en memoria aislada; no es una restauración de la base del proveedor | comunicado | `estado-correcciones-cambra-2026-10-18.txt` |
| Catálogo heredado de **1.584 sitios** sin revisar con el filtro nuevo; **35 colecciones** editoriales publicadas | comunicado | mismo archivo |
| Hueco de **131 minutos** entre ejecuciones de la automatización editorial; se desactivó y reactivó el disparador de 30 min | medido sobre el historial | `estado-radar-brain-2026-10-18.txt` |
| Kit de anuncios: **4 campañas, 140 € cada una, 14 días, 560 € en total, CPC máx. 1 €**, estado `local_proposal_not_published`, sin gasto autorizado | demostrado (el JSON lo declara así) | `/Users/xavimartinezcontero/Documents/Codex/2026-10-17/referenced-chatgpt-conversation-this-is-an/outputs/campaigns.json` y `CAMBRA_textos_y_URLs.txt` |
| Documento del 18 oct: **26 páginas, ~9.460 palabras** en el DOCX integrado + TXT independiente de 5.746 palabras; todas las páginas revisadas a tamaño legible | comunicado con hashes SHA-256 en el propio QA | `/Users/xavimartinezcontero/Documents/Codex/2026-10-18/referenced-chatgpt-conversation-this-is-an/work/link_behaviors_qa.txt` |
| Auditoría de solo lectura de BRAIN: **36 modelos de entidad**, 25 hallazgos B01–B25, **0 conectores OAuth conectados de 86** | comunicado, con rutas y líneas de código citadas | `.../2026-10-18/.../work/brain_audit.txt` |

Lo que el propio trabajo marca como **no demostrado**: facturación conjunta en euros brutos, entrega real del correo de revista, restauración probada, aislamiento entre dos cuentas reales, push operativo, app nativa, negocio Club/partners (membership_enabled=false, pago `not_configured`), y que el radar social se traduzca en publicaciones SOCIAL por lugar.

### 3.2 SLEEP ENGINE / SIK3 (19 de octubre)

Informes finales (PDF) en `/Users/xavimartinezcontero/Documents/Codex/2026-10-19/referenced-chatgpt-conversation-this-is-an-2/outputs/`: `SLEEP_ENGINE_SIK3_Molecular_Research_1.0.pdf`, `SIK3_diseno_computacional_1.0.pdf`, `SIK3_ampliacion_computacional_2.0.pdf`, `SIK3_SX014_vs_219_simulaciones_3.0.pdf`, `SIK3_WT_219_frente_N783Y.pdf`, `SIK3_N783Y_mecanismo_controles_ADMET_5.0.pdf`, `SIK3_comparacion_3D_y_prioridad.pdf`, `SIK3_validacion_minima_SX014_219_1.0.pdf`, `SIK3_proxima_prueba_viabilidad.pdf`.

Decisión que repiten todos: **GO** a una fase mecanística barata; **NO-GO** a afirmar que una molécula reproduce N783Y, reduce la necesidad fisiológica de dormir o es segura. Gasto externo declarado en esta fase: **0 €**.

| Cifra | Etiqueta | Dónde |
|---|---|---|
| Reanálisis fosfoproteómico: **11.696 sitios**; **2.207 con p nominal <0,05**; **782** además con cambio >1,5×; **80 con q(BH)<0,05**, de los que **38** superan además 1,5×; sensibilidad Welch-log2: 10 y 4. Verificado por mí: el CSV tiene 11.696 filas y `summary.json` da exactamente esos recuentos; error máximo de BH frente a SciPy 3,2×10⁻¹⁴ | demostrado y reproducible | `.../work/reproduction_check/SIK3_reproducible/phosphoproteomics/results/sites_reanalysis.csv`, `summary.json`, `verification.json` |
| **4.040 de 11.696 sitios tienen algún cero** (tratados como no observados); proteínas: 7.850, 94 nominales → 1 tras BH | demostrado | mismo `summary.json` |
| Auditoría del péptido de la variante: **19 filas de SIK3**, 7 secuencias peptídicas únicas, 12 posiciones; el péptido mutante esperado `IQPSSPPPYHPSNHLFR` **no aparece** en la tabla pública (0 filas); solo T469 y S551 están en la tabla diferencial (razones 1,127 y 0,695; p 0,796 y 0,559) | demostrado (`SIK3_rows: 19`, `exact_mutant_sequence_rows: 0`) | `.../results/SIK3_peptide_audit.json` y `paper_audit/reanalysis_QA.md` |
| Fenotipo publicado: ratones NY/NY duermen **31,8 min menos al día** (en los informes, «unos 32 minutos») y **~54 min menos en recuperación tras privación**, con delta NREM relativo mayor. n basales 16/19/15 y tras privación 11/9/13 | comunicado (es de Chen et al. 2025, auditado, no medido aquí) | `work/paper_audit/audit_notes.md` |
| Portadora humana: **una** mujer de más de 70 años, autorreporte ~3 h, actigrafía **6,3 h**; >500 variantes exómicas, 6 retenidas; frecuencia gnomAD publicada 6,02×10⁻⁵ | comunicado | mismo `audit_notes.md` |
| Confianza del modelo AlphaFold en la región de la variante: **pLDDT 35,41 en N735**, toda la ventana 720–750 por debajo de 50, frente a 94,52 de media en el dominio quinasa | comunicado (cálculo propio del proyecto sobre el modelo público) | `SIK3_N783Y_mecanismo_controles_ADMET_5.0.pdf` |
| Hipótesis nueva y falsable: N783Y convierte PPPN en PPPY y **el recuento de motivos PPxY pasa de 2 a 3** (resultado determinista de secuencia) | demostrado por cálculo de secuencia, según el informe | mismo PDF |
| Docking fase 3: **42 corridas, 840 poses**, 3 receptores, Vina + Vinardo; 392 optimizaciones de confórmeros; 602 geometrías de deformación; AUC descriptiva Vina 0,75 / Vinardo 0,62 con 6 compuestos | comunicado (el paquete con tablas está en los ZIP, que no he abierto) | `SIK3_SX014_vs_219_simulaciones_3.0.pdf` |
| Dinámica molecular: **3 réplicas por molécula, 100 ps de producción cada una (0,60 ns de producción, 1,02 ns integrados)**; RMSD mediano 0,70–0,77 Å (219) y 0,84–1,14 Å (SX-014); contacto Lys95 en 95/96/98 % (219) y 90/98/89 % (SX-014) | medido en el propio trabajo; el informe avisa de que 100 ps no demuestran afinidad | mismo PDF |
| Cribado SLEEP8 previo: **24 estructuras propuestas**, 5 a docking + 3 controles, semilla 783, cajas 26 Å, exhaustividad 8. Comprobado en los logs: 219 **−10,06**, MRIA9 **−10,24**, S8-07 **−9,935** kcal/mol en 8R4O | demostrado (logs de Vina) | `/Users/xavimartinezcontero/Documents/Codex/2026-10-19/investiga-si-podemos-dise-ar-desde-2/sik3_analysis/*_8R4O_783.log` y `REPRODUCIBILITY.txt` |
| ADMET comparado 219 / SX-014: MW 458,44 / 428,41; cLogP 4,25 / 4,04; TPSA 88,65 / 70,63 Å²; BBB ADMET-AI 0,558 / 0,510 pero RF 0,740 / 0,890 (**los métodos se contradicen**); hERG 0,679 / 0,471 y RF 0,868 / 0,865; unión plasmática predicha 97,27 % / 87,65 % | medido con modelos locales; el informe lo declara HOLD, no ventaja demostrada | `SIK3_N783Y_mecanismo_controles_ADMET_5.0.pdf` |
| Dominio de aplicación de los modelos: vecinos más próximos a Tanimoto **0,21–0,25**; BCRP propio AUROC 0,927 (n=1.175); ESOL RMSE externo 1,029 logS (n=54) | medido | mismo PDF |
| Comparación 3D de cuatro cocristales: resoluciones 2,725 / 2,838 / 2,416 / 1,900 Å; RMSD Cα 1,245 / 1,166 / 1,057 / 0 Å; 18–21 residuos a ≤4 Å; Gly147 se desplaza 0,954 Å y Gly148 1,929 Å; verificación independiente con SciPy/KDTree | demostrado (paquete reproducible con hashes) | `SIK3_comparacion_3D_y_prioridad.pdf`, `work/structure_compare/results/summary.json` |
| Cruce con farmacología: la fosforilación de N783Y **no se parece** a la inhibición pan-SIK aguda (HG-9-91-01): ρ de Spearman 0,014 y 0,015 sobre 1.370 y 1.232 sitios emparejados, ~49–51 % del mismo signo; ningún sitio con q<0,05 en ambos estudios | medido (análisis propio sobre tablas públicas) | `SIK3_WT_219_frente_N783Y.pdf` |
| Control T221E: **41,99 % de la actividad del WT** (media de 40,73 / 47,10 / 38,14 %) recalculado de los datos fuente de Kim 2022 | medido (cálculo nuevo del proyecto) | mismo PDF |
| Potencias de herramientas SIK recopiladas (nM): 219 >500/>500/0,1–10; MRIA9 55/48/22 radiométrico con PAK2 a 41 nM; GLPG3970 dual SIK2/3; HG-9-91-01 250/67/430 | comunicado (recopilación de literatura, ensayos no comparables entre sí) | `work/compound_review/compound_review.md` |
| Validación mínima propuesta para SX-014: **336 pozos** (1 jornada) → 672 más → **1.008 pozos** en total previsto; coste pendiente de cotización, sin compras | propuesta, no ejecutada | `SIK3_validacion_minima_SX014_219_1.0.pdf` |

Prompt maestro de investigación (documento aparte, para encargar la revisión completa): `/Users/xavimartinezcontero/Documents/Codex/2026-10-19/referenced-chatgpt-conversation-this-is-an/outputs/SLEEP_ENGINE_Prompt_maestro_Sleep_Need_Reduction.docx` (fuente en `work/prompt.txt`, 31 KB, y `work/references.txt`). Objetivo declarado como hipótesis no demostrada: dormir 4–6 h con equivalencia funcional a ~8 h, evaluando 6, 5 y 4 h por separado. Dianas priorizadas: Proceso S, SIK3, NPSR1, DEC2/BHLHE41, ADRB1, GRM1.

### 3.3 Monsieur Vénus (28 de octubre)

Entregables: `/Users/xavimartinezcontero/Documents/Codex/2026-10-28/referenced-chatgpt-conversation-this-is-an/outputs/Monsieur_Venus_Dossier_y_Tratamiento{,_V2,_V3}.docx` (+ PDF y `Monsieur_Venus_Recursos_visuales.zip`, 4,8 MB).

| Dato | Etiqueta | Dónde |
|---|---|---|
| Largometraje de 120 min (intervalo 115–125), **44 secuencias** (comprobado: 44 encabezados de secuencia en el tratamiento v3), 3 actos, boda entre los minutos 56–67 | demostrado en el texto | `work/v3/tratamiento.txt`, `work/v3/dossier.txt` |
| Presupuesto objetivo **4,5–5 M€** (modelo central 5 M€ antes de incentivos), **36 jornadas** principales, ~70 figurantes en la boda | propuesta de desarrollo, sin ofertas reales | `work/v3/produccion.txt` |
| **12 pasajes franceses verificados** (R01–R12) de la edición Brossier 1889, con traducción propia; la primera edición de 1884 **no** se ha cotejado (Gallica no accesible en esa sesión) | demostrado y, a la vez, limitación declarada | `work/revision_original.txt`, `work/v3/fuentes.txt` |
| Reparto deseado: Lily-Rose Depp (Raoule), Benjamin Voisin (Jacques), Amanda Lear (Ermengarde), Julien de Saint Jean (Adrien). Sin contacto, disponibilidad ni honorarios | solo deseo de casting, declarado | `work/v3/dossier.txt` |
| Música: 10 títulos candidatos anteriores a 1996 con fecha de edición verificada fuente a fuente (Portishead *Dummy* 08/1994, Tricky *Maxinquaye* 1995, Daft Punk *Da Funk* 15/05/1995 SOMA025, Björk *Post* 1995, Mylène Farmer *Anamorphosée* 17/10/1995); **6–8 usos finalmente licenciados** como propuesta; ninguna licencia conseguida | comunicado con enlaces a catálogos oficiales | `work/music_fashion_rights.md`, `work/v3/fuentes.txt` |
| Derechos: Rachilde en dominio público según plazo francés L123-1 y derecho moral L121-1; aplicación territorial a revisar por un profesional | comunicado | `work/v3/fuentes.txt` [S24, S25] |
| **Cambio de época entre versiones**: el dossier V1 y V2 y las notas de trabajo sitúan la acción en **1996**; la V3 la traslada a **1995** (comprobado contando menciones de año: V2 solo 1996, V3 10 menciones de 1995). Las notas de música y continuidad siguen tituladas «París 1996» | demostrado | `work/dossier.txt`, `work/v2/dossier.txt`, `work/v3/dossier.txt`, `work/music_fashion_rights.md` |

Aviso de contenido que el propio dossier declara: violencia sexual narrada sin detalle gráfico (violación conyugal añadida por esta adaptación, no del original), violencia física y desnudez adulta no sexualizada; protocolo de coordinación de intimidad y consentimiento específico para escaneos y moldes del actor.

### 3.4 Videojuego y financiación (21 de octubre)

`/Users/xavimartinezcontero/Documents/Codex/2026-10-21/referenced-chatgpt-conversation-this-is-an/work/contexto-financiacion.md` (2,4 KB) es el capítulo 24 de un SPEC cuyo resto no está aquí. Recoge interés por ayudas (CNC FAJV, Bpifrance, ayudas españolas al videojuego, CDTI NEOTEC, ENISA, ACCIÓ, Europa Creativa MEDIA, EIC) y rondas privadas, y deja escrito que **no se verificaron convocatorias, importes, plazos ni elegibilidad** y que ninguna cifra es presupuesto aprobado. Decisión del usuario en esa fecha: montar OpenCode con Qwen; MiMo y MiniMax quedaron como alternativas sin elegir. Sociedad española o francesa: abierto.

---

## 4. Contraste con WeightLab / Interacciones

Busqué por grep «weightlab», «wl2x», «exl3», «cuantiza», «interaccion», «olfuck» en todos los .md/.txt/.json/.html de mi zona (excluyendo librerías copiadas). **Cero coincidencias reales**: los únicos aciertos fueron la palabra «interacciones» en sentido químico/proteico y «trace» dentro de texto corriente.

| Comprobación | Resultado |
|---|---|
| ¿Hay material de WeightLab en 2026-10-17 a 2026-10-28 de Codex? | **NUEVO**: no hay nada; toda esta zona es CAMBRA/BRAIN, SIK3 y cine. Nada que cruzar con `AUDITORIA_WEIGHTLAB.md` ni con `MATRIZ_INTERACCIONES.csv`. |
| ¿Contradice algo de lo ya recogido? | No he encontrado ninguna contradicción porque no hay solapamiento temático. |

Es decir, estas fechas son **íntegramente NUEVAS** respecto a la auditoría de WeightLab y a la matriz de interacciones.

---

## 5. Lo desfavorable (lo que no salió bien o sigue sin demostrarse)

1. **CAMBRA no tiene un techo de coste real cerrado.** Hay 181,39 € reservados en Google en octubre sin conciliar y un cargo Apify de 22,80 USD sin desglose fiscal, frente a un máximo autorizado de 150 €/mes. Reserva ≠ factura, y nadie lo ha convertido todavía a euros brutos.
2. **La salida editorial de BRAIN es casi nula**: la edición comprobada tenía **una** pieza, con 28 pistas bloqueadas (14 UNSUPPORTED_CLAIMS, 8 EDITORIAL_BLOCKING, 3 TOO_SHORT) y 38 de 46 revisiones de IA no elegibles.
3. **El piloto de Apify caducaba el 24 de octubre a las 00:00 de París** y la renovación quedó preparada pero sin guardar. En estas carpetas no hay prueba de que se renovara: puede que todo el radar lleve dos meses parado.
4. **Datos de lugar sucios**: 67 lugares importados sin dirección ni coordenadas; eventos de Asnières o Invalides atribuidos a «Buttes-Chaumont, 19e»; deduplicación por dominio que puede fundir sucursales distintas.
5. **Correo de revista frágil**: deduplicación por slug (un cambio de título reenvía: pasó con «La Station», dos envíos el 17 oct), marca como anunciado aunque fallen envíos, corta a 300 destinatarios sin cola.
6. **Sin entorno aislado ni respaldo completo**: solo rama main, staging sin configurar, la vista previa usa datos de producción y el exportador omite las entidades nuevas del radar.
7. **Club y partners siguen apagados**: membership_enabled=false, pago de membresía `not_configured`, cero contratos, ofertas y pedidos. «Enero de 2027» es solo lo que dice la pantalla Access.
8. **Push no existe**: el código pide permiso al navegador pero no crea suscripción ni entrega mensajes. No hay app nativa probada.
9. **SIK3: la pregunta central sigue abierta.** El dominio simulado (residuos 62–384) **no contiene la variante N783Y**; ninguna simulación la incluye. No se ha medido inhibición de SX-014: es una molécula propuesta, sin lote físico.
10. **Los dos métodos ADMET se contradicen** en barrera hematoencefálica y no confirman la supuesta mejora de hERG; los compuestos están fuera del dominio de aplicación de los modelos (Tanimoto 0,21–0,25 con los vecinos más próximos).
11. **La estadística publicada por Chen se cae mucho al corregir**: 782 sitios «alterados» pasan a 38 con BH+1,5× y a 4 con Welch-log2. Y el sitio clave S779 **no se puede comparar entre genotipos** porque el péptido mutante no está en la tabla pública.
12. **El fenotipo no es el objetivo**: dormir 32 min menos con más delta NREM relativo no demuestra menos necesidad de sueño. Todos los informes lo repiten como NO-GO.
13. **MM/GBSA y energía libre (RBFE) quedaron aplazadas**; las extensiones de dinámica y los cuatro controles estaban «en curso» al cerrar el documento 5.0, así que ese resultado no está en esta carpeta.
14. **Monsieur Vénus arrastra una incoherencia de época** entre V1/V2 (1996) y V3 (1995) que no se propagó a las notas de música y continuidad, y la edición de 1884 nunca se cotejó.
15. **324 MB de disco gastados en un instalador de VSCode** dentro de la carpeta de trabajo del 21 de octubre, en un disco con ~800 MB libres.

---

## 6. Pendientes concretos que dejó el trabajo

1. Conciliar en euros brutos Base44 + Google + Apify + impuestos y bloquear reservas al llegar al techo de 150 €.
2. Confirmar si se renovó la clave de Apify después del 24 de octubre y si el radar y el puente editorial siguen vivos.
3. Corregir los 50 errores de tipos de CAMBRA (14 archivos, listado completo disponible).
4. Dar identidad por sede física (dirección, ciudad, coordenadas) a los lugares importados y propagar cierres y retiradas.
5. Rehacer la cola de correo: identificador estable de pieza, cola por destinatario, reintentos idempotentes, control de concurrencia.
6. Montar un entorno aislado y un respaldo completo con restauración ensayada, más alarmas externas por ausencia de ejecuciones.
7. Probar privacidad con dos cuentas reales (bloqueo en ambos sentidos, borrado completo) en ese entorno aislado.
8. Decidir Club/partners y push antes de prometer fechas.
9. SIK3: pedir a los autores de Chen los constructos y datos individuales (contacto publicado; la consulta sigue sin enviarse) y montar la comparación WT / N783Y / WT parcialmente inhibida.
10. SIK3: ejecutar los cuatro controles de dinámica ya fijados (pose alternativa de SX-014, PAT-048, SX-014 en 8R4U, 219 en 8R4U) y publicarlos completos.
11. SX-014: validación de identidad, actividad e interferencias en SIK1/2/3 (etapa 1 de 336 pozos) antes de cualquier colección de moléculas.
12. Probar la hipótesis PPxY con péptidos WT/NY frente a dominios WW de especificidad conocida.
13. Monsieur Vénus: unificar 1995 en todos los documentos de trabajo y cotejar la edición de 1884 si se quiere sostener «más fiel».
14. Monsieur Vénus: nada de música, localizaciones ni reparto está negociado; el dossier es el paso previo a una productora francesa.
15. Limpieza de disco: borrar el ZIP de VSCode, las copias repetidas del suplemento sd02.xlsx, los renders intermedios y la carpeta `vendor/` (≈500 MB recuperables sin perder trabajo propio).

---

## 7. Qué no he leído y por qué

- **ZIP de paquetes reproducibles** (`SIK3_SX014_vs_219_codigo_datos_3.0.zip` 125 MB, `SIK3_N783Y_5.0_datos_y_codigo.zip` 39 MB, `SIK3_codigo_datos_reproducibles.zip` 38 MB, `SIK3_ampliacion_codigo_datos_2.0.zip` 18 MB, `SIK3_WT_N783Y_analisis_reproducible.zip` 14 MB, `SIK3_diseno_codigo_datos.zip` 11 MB, `SIK3_comparacion_3D_reproducible.zip` 4,4 MB, `SLEEP8_SIK3_computational_package.zip` 4,1 MB, `CAMBRA_Paris_kit_campanas.zip` 27 MB, `Monsieur_Venus_Recursos_visuales.zip` 4,8 MB): no se descomprimen por la regla de disco; sus contenidos están casi siempre también sueltos en `work/`, que sí he mirado.
- **Suplementos y artículos de terceros** (`TableS2.xlsx` 148 MB de Wang 2018, `pnas.2500356122.sd02.xlsx` 26 MB, `supplementaryFiles.zip`, `oster_mmc1.pdf`, `patent_WO2020239658A1.html`, `article.html`, `mujahid2017.html`, `wang2018.html`): existen, están descargados, y los descarto como material propio del usuario.
- **Los 1.248 archivos .py y las 477 imágenes PNG**: he mirado propósito y nombres, no línea a línea. Las páginas de render son imágenes de los PDF que sí he leído.
- **CSV grandes de resultados** (`hg_peptide_contexts.csv` 10,6 MB, `proteins_reanalysis.csv` 9,9 MB, `hg_wt_sd.csv`, `hg_sleepy.csv`, `chen_sites_reanalysis.csv`): leí cabecera, recuento de filas y el `summary.json` que los resume; no su contenido fila a fila.
- **`cambra-brain-backup-2026-10-18.json` (7,1 MB)**: copia de seguridad de datos de la app. No la he recorrido para no tocar datos de usuarios y de terceros.
- **DOCX finales**: leídos a través de sus fuentes de texto (`report_content.txt`, `merged_content.txt`, `v3/*.txt`) y de sus QA con hashes; no he extraído el XML de los .docx.
- **Carpetas fuera de mi tramo**: 2026-10-04, 2026-10-08, 2026-10-09 y 2026-10-29 de Codex, y todo lo demás del disco.
- **`librerías vendor/` y `analysis_venv/`**: entornos y librerías de terceros, excluidos por la regla de inventario.
