# Codex noviembre E — carpetas 2026-11-11 a 2026-11-16

Zona revisada (solo lectura): `/Users/xavimartinezcontero/Documents/Codex/2026-11-11`, `2026-11-15`, `2026-11-16`.
No existen carpetas 2026-11-12, 2026-11-13 ni 2026-11-14 en ese árbol.

## 1. Inventario

Recorrido sin `node_modules`, `site-packages`, `.git`, `.venv`, `venv` ni `__pycache__` (61 directorios de ese tipo omitidos).
Total: **13.173 archivos, 2.225.692.071 bytes**. Únicos por SHA-256: **10.874 archivos, 1.977,5 MB**; es decir **2.299 duplicados exactos**.

| Carpeta | Archivos | Tamaño | Duplicados | Qué es |
|---|---:|---:|---:|---|
| `2026-11-11/new-chat` | 0 | 0 B | 0 | vacía (solo `work/` y `outputs/`) |
| `2026-11-11/referenced-chatgpt-conversation-this-is-an` | 229 | 67,8 MB | 173 | NENA76 C1 primer paquete del día: protocolo general, modelo alostérico OR51E2, comparación LORAX/MolOR, inventario M2OR humano |
| `2026-11-11/referenced-chatgpt-conversation-this-is-an-2` | 11.852 | 1.537,9 MB | 1.923 | NENA76 C1 rondas R2→R5 + TRIPLE_KIT. **De eso, ~1.137 MB (9.231 archivos) son el depósito Julia/PySR de `work/r4_pysr/`, no trabajo propio** |
| `2026-11-15/referenced-chatgpt-conversation-this-is-an` | 17 | 0,1 MB | 0 | revisión e instalación de la habilidad `olfactory-science` |
| `2026-11-16/referenced-chatgpt-conversation-this-is-an` | 1.075 | 516,8 MB | 203 | presentación de inversores OLFUCKTORY (6 variantes .pptx) + investigación de negocio |

El inventario completo con hashes queda en `agentes/codex_nov_e/inventario.tsv` (ruta, bytes, sha256, duplicado-de).

## 2. Proyectos encontrados

1. **OLFUCKTORY / NËNA-76 capacidad 1** (11-11). Ciencia: predecir activación de receptores olfativos humanos a partir de molécula + receptor + concentración. Cinco entregas en un día y medio: `NENA76_C1_20261111`, `NENA76_TRIPLE_KIT`, `NENA76_C1_R2`, `R3`, `R4`, `R5`.
2. **Habilidad olfactory-science** (11-15). Paquete de habilidad instalado en `~/.codex/skills/olfactory-science` con revisión de seguridad y once pruebas funcionales.
3. **OLFUCKTORY investor deck / CAMBRA Global SASU** (11-16). Seis presentaciones de inversores construidas por código (`deck.mjs`) más una nota de investigación de negocio con fuentes.

No hay nada de WeightLab, Interacciones, Órbitas, AQUA, TRACE ni cuantización de modelos en esta zona. Las coincidencias de `grep` por «quantiz» salen todas de bibliotecas de terceros dentro de `work/r4_pysr/venv/`.

## 3. Hallazgos con cifra

### 3.1 NËNA-76 capacidad 1 — resultado global

**La capacidad 1 sigue abierta en las cinco rondas. Ninguna fórmula candidata supera a sus controles en una prueba externa.** Esto está *demostrado* dentro de las reglas de cada ronda (y lo dicen los propios informes, sin adornar).

| Ronda | Datos de desarrollo | Prueba externa | Resultado principal | Archivo |
|---|---|---|---|---|
| TRIPLE_KIT | 303 resúmenes M2OR → 286 diagnósticos | ninguna (piloto) | La fórmula simbólica se reduce a la constante pEC50 = 4,02123 | `outputs/NENA76_TRIPLE_KIT/INFORME.txt` |
| R2 | 303 filas, 54 genes, 5 estudios | Zhang/Chinese Medicine 2026, 24 pares | Fórmula 1,3457 MAE **peor** que la constante 1,1963 (−12,5 %); mejor que Ridge100 1,6671 (+19,3 %) | `outputs/NENA76_C1_R2/INFORME.txt` |
| R3 | 201 filas, 46 genes, 6 DOI | Ihara 2025, 74 pares | Fórmula R3 0,9523 sin calibrar vs 0,8619 control; con 7 referencias 0,6667 vs 0,6873 (solo −3,0 %, IC cruza cero) | `outputs/NENA76_C1_R3/INFORME.txt` |
| R4 | 282 obs., 7 DOI, 48 genes | Hirao (13 pares) + Hopf (38 pares) | PySR elige **una constante** pEC50 ≈ 3,98; ΔMAE +0,0886 (Hirao) y +0,0380 (Hopf) frente a la media: falla el criterio | `outputs/NENA76_C1_R4/INFORME.txt` |
| R5 | 337 obs., 9 DOI, 49 genes, 129 conectividades, 134 estructuras | Kuhns 2019 OR51E1, 1 par nuevo + 2 repetidos | GP elegido 0,1504 en el par nuevo; la media global acierta más (0,0822). Puerta: `gate_passed: false` | `outputs/NENA76_C1_R5/INFORME.txt` |

Estado de traspaso, literal, en `outputs/NENA76_C1_R5/ESTADO_PARA_CONTINUAR.json`: `capacity1_solved: false`, `hybrid_promoted: false`, `new_PySR_search: false`, `frozen_files: 98`.

### 3.2 Cifras comprobadas contra los datos (demostrado)

Recalculadas por mí, coinciden exactamente con lo que dicen los informes:

| Afirmación | Comprobación | Fuente de datos |
|---|---|---|
| R5: 337 observaciones, 9 DOI, 49 genes, 134 estructuras | 337 filas, 9 DOI, 49 genes, 134 SMILES únicos | `NENA76_C1_R5/development/training_cohort.csv` |
| R5: congelados 98 archivos a las 12:22:54 UTC del 12/11/2026 | `n_files = 98`, `utc = 2026-11-12T12:22:54.381809+00:00` | `NENA76_C1_R5/FREEZE_BEFORE_EXTERNAL.json` |
| R5: GP 0,1504 / media global 0,0822 / media por estudio 0,0769 / kernel 0,1796 / Ridge100 0,4728 en el par nuevo | 0,150448 / 0,082184 / 0,076944 / 0,179604 / 0,472820 | `NENA76_C1_R5/evaluation/novel_pair/metrics.csv` |
| R5: MAE 0,3963 del GP en las 3 medidas claras | 0,396302; mediana por estudio 0,392132; kernel 0,386789; Ridge100 0,343958; media global 0,427890 | `NENA76_C1_R5/evaluation/all_quality_study/metrics.csv` |
| R5: 4-metilvalérico 61 µM sobre OR51E1 | pEC50 observado 4,21467 = −log10(61·10⁻⁶) | `NENA76_C1_R5/evaluation/novel_pair/predictions_with_observations.csv` |
| R5: cribado 17.600 registros = 12.800 humanos + 1.600 controles + 3.200 murinos; 992 n.d. conservados | las tres cifras y los recuentos de fila del CSV coinciden | `NENA76_C1_R5/external/chom2026_screening/SAFE_SCREENING_SUMMARY.json` y los CSV |
| R5: 1.594 SMILES interpretables, 6 fallidos, 1.491 conectividades, 402 centros quirales sin asignar, 8 filas con par ya consumido | idénticos | `.../chom2026_screening/CHEMICAL_QC_SUMMARY.json` |
| R4: 282 observaciones de desarrollo; R3: 201; R2: 303; Mainland aceptado: 192 | 282 / 201 / 303 / 192 filas | `R4/development/training_cohort.csv`, `R3/potency/inputs/training_cohort.csv`, `R2/potency/inputs/training_cohort.csv`, `R2/repair/data/training_mainland_accepted.csv` |

### 3.3 Ecuaciones y diagnósticos reutilizables (demostrado como matemática, no como biología)

- **R5, modelo final** `gp_interaction_b1_s4` (regresión gaussiana jerárquica conjugada), en `NENA76_C1_R5/INFORME.txt` líneas 24-33: `K(m,r;mᵢ,rᵢ)=T·R` con T = Tanimoto de Morgan quiral radio 2 / 1024 bits y R = coseno de 3-mers al cuadrado; `C = I + 25·11ᵀ + K + 4·ZZᵀ`; `α = C⁻¹(y − 4·1)`. Los 337 coeficientes α se entregan en `models/final/gp_coefficients.csv`.
- **R4, fórmulas PySR reales**: `pEC50 = 3,98327555 + tanh[zMW·zFWY²·(0,75137223 − zTPSA)]` (acotada entre ≈2,98 y 4,98) y `pEC50 = 3,98 − 0,17845992·(zMW + zCSP3²)·(zTPSA + zCSP3 − 0,42315245)`. Otra candidata se reduce exactamente a constante porque contiene `fFWY − fFWY`.
- **Identificabilidad del modelo operacional (derivación propia verificada con SymPy y Decimal de 60 cifras)**, en `2026-11-11/referenced-chatgpt-conversation-this-is-an/outputs/NENA76_C1_20261111/model/ECUACIONES_Y_REPRODUCCION.md`: con B=0 y n=1 el modelo alostérico de Abaffy colapsa a Hill con `T = Em·τA/(1+τA)` y `C = KA/(1+τA)`; para cualquier `Em > T` existe un `(τA, KA)` que da la misma curva. **Un ajuste perfecto no recupera una afinidad única.** Esto es lo más transferible a la IAG de todo el bloque: es una prueba de no identificabilidad, no un resultado negativo de datos.
- **Cinco causas del fallo de transferencia** (R5, líneas 14-19): cobertura insuficiente (40/49 genes y 113/129 conectividades aparecen en un solo estudio; solo 7 pares gen×molécula se repiten entre DOI; diseño de 187 columnas con rango 176, o sea 9 dependencias extra); representación que no distingue enantiómeros; predicciones casi constantes (factores de alejamiento del ancla 0,00881 en Hirao y 0,02605 en Hopf); cambio de distribución (el desplazamiento medio explica 85,49 % del MSE en Hirao y solo 9,67 % en Hopf); y discrepancia experimental entre laboratorios.
- **Discrepancias publicadas entre estudios, medidas**: eugenol–OR10G4 da pEC50 5,35 en Ihara 2025 y 3,59 en TCM 2026 (≈58 veces en EC50); ácido butírico sobre OR51E1 da 540 µM en Kuhns frente a ≈95,6 µM en una fuente de desarrollo (5,65 veces) con el núcleo del receptor coincidente.
- **Calibración bayesiana (R3)**: Gibbs bloqueado, 4 cadenas, 2.000 calentamiento + 6.000 retenidas; Rhat máximo 1,00079, ESS bulk mínimo 6.691, ~8 s de CPU. Diseño 201×131 con rango 115 → 16 direcciones no identificadas. Sensibilidad material al prior: la desviación entre estudios pasa de 0,356 a 0,592 pEC50.
- **Coste medido**: R2 potencia 3,0 s CPU; R3 refit ≈2 s y curvas ≈38 s; R4 110 búsquedas PySR reales en 211,902 s de CPU (más 674,4 s de reloj de importación); R5 entrenamiento/selección 55,85 s CPU y 69,81 s de pared, 1.727 candidatos interiores. Todo CPU local, sin GPU, sin nube facturada, en las cinco rondas.

### 3.4 Habilidad olfactory-science (11-15) — demostrado

- ZIP de 20.813 bytes, SHA-256 `2ec34afeb421d2efb77a7be8df7bf947f91a89c4baa189eed4c16cc12608af3d`, ocho archivos instalados, los ocho verificados por SHA-256. Revisión estática: sin rutas de escape, enlaces simbólicos, red, credenciales ni escritura de archivos. Once pruebas funcionales pasadas.
- **Seis limitaciones encontradas y escritas** (`outputs/informe-instalacion-olfactory-science.txt`): el comprobador IFRA evalúa fila a fila y **no suma duplicados** (dos filas de coumarin al 5 % con dosis 20 % y categoría 4 pasan por separado aunque su suma supere el límite); acepta porcentajes negativos y NaN devolviendo OK; no agrega componentes de aceites naturales; **la base normativa es parcial, solo coumarin tiene límite numérico**; el simulador usa receptores y afinidades inventados; la documentación presupone PubChem, que no estaba disponible.

### 3.5 OLFUCKTORY investor deck (11-16) — mezcla de comunicado y medido

Las notas de negocio (`work/business_notes.txt`) son **lo más valioso del día** porque etiquetan cada cifra. Primera línea: «SOURCE DECK FACTS (company-supplied, not independently audited)».

Cifras **solo comunicadas** por la propia empresa en el seed deck (`work/references/seed_pdf.txt`): exactitud 0,784 frente a 0,729 del estado del arte público «en el mismo examen»; 621k moléculas en biblioteca; 2,9M observaciones de 54 fuentes; 243 términos de olor; 9.678 moléculas selladas fuera de todo entrenamiento; 378 receptores y 127 glomérulos modelados; 4/4 predicciones de bulbo selladas y cumplidas; 263/263 estándares regulatorios verificados; 6.000+ pruebas automáticas.

Medidos o registrados por el propio trabajo del deck:
- Las seis presentaciones finales están en `outputs/`, de 1,37 MB a 9,15 MB. La «Final» tiene **29 diapositivas**, SHA-256 `e38bd14a…`, 4.837.586 bytes, 0 hallazgos de integridad, y lo dice con límite explícito: «Structural package checks only; no slide text… were inspected» (`work/build/final-validation-v2.json`).
- Presupuesto del seed, p25, en miles de euros: equipo 446 + laboratorios externos 190 + datos/licencias/IP 105 + regulatorio/legal 95 + cómputo/infraestructura/GTM 110 + contingencia 70 = **1.016 bruto**, 921 neto tras ayuda francesa de 95. **La aritmética del deck no cierra**: las propias notas avisan de que 47k/mes y 21 meses de autonomía no reconcilian con 921/18 = 51,2k/mes.
- Petición: **€1.000.000 por el 10 %**, €9M pre-money, 18 meses de programa y 21 de autonomía neta de ayuda no dilutiva (seed p21).
- Mercado, contado hacia arriba desde cuentas anuales publicadas: Givaudan Fragrance & Beauty CHF 3,830 mm (I+D de grupo CHF 551 m, **no solo fragancia**); DSM-firmenich Perfumery & Beauty €3,760 mm; IFF Scent $2,479 mm; Symrise Scent & Care ≈€1,9 mm. La nota prohíbe sumarlos como TAM.
- Modelo financiero **ilustrativo** 2027/2028/2029 (€k): ingresos 130/480/1.185; EBITDA −559/−490/−125,7; caja de cierre antes de ampliación 401/−149/−354,7. Escenario malo: EBITDA −604,5/−670/−587,85. Explícito: «no contracted revenue evidenced», pérdidas también en 2029.
- Lo que la propia empresa declara **no tener**: «No LOIs, no pilots yet» (investor p21, repetido en la slide 21 del PPTX: «NO LETTERS OF INTENT. NO PILOTS. NOT YET.»).
- Apéndice del seed con autocrítica (p26-28): los descriptores contra paneles humanos alcanzan «about a third of the ceiling two human raters reach with each other»; los receptores funcionan «excellent inside its training data. Outside it, the measurement has no power yet»; **«Does the bulb help? Controls passed, power up 3,6×, no effect»** — una respuesta negativa comprada y publicada.
- Error de 100× encontrado dentro de un modelo publicado que el campo usa (seed p27): el artículo dice 0,65 nS por sinapsis de olor, el código aplica 42-100 nS (×1.000 y después ÷10); a la escala correcta r = 0,85 frente a −0,14 a la escala en uso; y 0,997 por tiempo del primer disparo frente a 0,379 por recuento. «Three of those were our own results, and we corrected them in public.»

## 4. Lo desfavorable

1. **Cinco rondas, cero mejoras validadas.** En R2 la fórmula pierde 12,5 % contra una simple constante; en R4 la búsqueda simbólica *elige* una constante; en R5 la media global predice mejor que el modelo elegido en el único par nuevo. Ninguna puerta previa se ha superado nunca.
2. **R5, el modelo elegido no es el mejor ni siquiera entre sus hermanos.** En el par nuevo, `ablation_chemical` (0,0691), `gp_sum_b1_s4` (0,0886) y `gp_sum_b10_s4` (0,1403) baten a `gp_interaction_b1_s4` (0,1504); en las tres medidas claras, RandomForest (0,3370) y Ridge10 (0,3514) baten a todos los GP. El informe menciona Ridge100 pero no nombra que RF es el mejor de esa tabla. No se promovió nada después del test, que es lo correcto, pero conviene saberlo.
3. **Intervalos inútiles en la práctica.** La cobertura del 95 % en LODO fue 96,44 %, pero con anchura media **4,64 unidades pEC50**: más de cuatro órdenes de magnitud de concentración. Cubrir no es predecir.
4. **Pruebas externas minúsculas.** R5 descansa sobre **un (1)** par nuevo de 6 curvas humanas, de las que se excluyeron 2 por intercambio de valores entre texto y figura y 1 por estereoquímica sin especificar. La regla previa pedía ≥8 moléculas: ningún caso es evaluable confirmatoriamente.
5. **Independencia parcial en varias rondas.** Hopf era un contraste retrospectivo (sus 47 EC50 ya se habían extraído el 5 de noviembre); Hirao comparte laboratorio Ajinomoto con Ihara, presente en entrenamiento; el DOI de Zhang ya aparecía en el censo R1-R10. Los informes lo dicen, pero el lector apresurado leerá «externo» como «prístino».
6. **Los datos se queman.** Cada ronda declara consumidas sus fuentes (TCM, Ihara, Hirao, Hopf, Kuhns, CHOM). Quedan cada vez menos estudios humanos numéricos reservables.
7. **Faltan los datos crudos de Hopf, embargados hasta el 15 de enero de 2027**, y no se accedió a ellos. OR2L13/Circulation 2026 quedó bloqueado por no publicar puntos numéricos.
8. **Fuga de disco:** `work/r4_pysr/` guarda ~1,14 GB de depósito Julia y entorno virtual dentro de la carpeta de trabajo. No aporta nada al traspaso y es casi el 60 % de los bytes únicos de la zona.
9. **Dos decks con cifras incompatibles.** El seed (noviembre) dice 621k moléculas, 2,9M observaciones y 243 términos; el investor (portada diciembre) dice 456.242 moléculas, 47.856 con medida experimental y 106 términos. Lo mismo con el mercado: seed €46,8 mm de ingredientes y €25M direccionables; investor €63,7 mm de producción EU-27 y €10-30M direccionables. Y la petición cambia de **€1M por 10 %** (seed) a **€2M por 16 meses** (investor, slide 23). Las propias notas avisan: no se puede deducir cuál es la petición vigente por la fecha de portada. **Antes de enseñar cualquiera de los seis PPTX hay que decidir una sola versión de cada cifra.**
10. **El seed se contradice a sí mismo** en la extracción regulatoria: p8 dice «263/263 regulatory standards verified, zero errors in audit» y p26 dice «Zero errors in sixty, audited against the official text».
11. **Riesgo de sobreafirmación en el deck frente a lo que la propia investigación interna demuestra**: el deck vende predicción de potencia de receptor como «exploratory», lo cual es honesto, pero NËNA-76 R2-R5 muestra que a día de hoy una constante gana. Ese es el estado real de la capacidad que el deck llama «predict receptor potency».
12. **La habilidad instalada no debe usarse como certificación**: su base IFRA solo tiene un material con límite numérico y el comprobador devuelve 0 con entradas inválidas.
13. `work/replica/source-inspection.txt` contiene literalmente `[object Object]`: un volcado de JavaScript fallido, sin información.

## 5. Pendientes

1. **Decidir la cifra canónica** de biblioteca molecular, observaciones, términos de olor, mercado direccionable y petición de la ronda. Hoy hay dos juegos incompatibles en la misma carpeta.
2. **Reconciliar el presupuesto**: 1.016 brutos / 921 netos / 18 meses / 47k mes / 21 meses de autonomía no cuadran entre sí.
3. Conseguir **curvas humanas numéricas de un estudio nuevo** con unidades, identidad, constructo, concentraciones, réplicas y controles comunes, que es el bloqueo científico declarado en R5. Sin eso no hay sexta ronda que pueda concluir nada.
4. Antes de usar el banco GPCR-seq (CHOM 2026) para actividad hay que **resolver la dosis** (no hay columna de concentración en S1A/S1B), el criterio de respuesta y los controles.
5. Las seis curvas OR2B11 del suplemento CHOM son gráficas: faltan puntos numéricos o EC50 tabulados.
6. Pedir a los autores: archivos Prism o tablas por réplica de OR51E2; parámetros fijos/libres de Abaffy; matriz de cribado e identidades ambiguas de Ajinomoto. **No se ha enviado ninguna solicitud.**
7. Los datos crudos de Hopf se liberan el **15 de enero de 2027**: hay una fecha que vigilar.
8. Arreglar el comprobador IFRA (suma de duplicados, validación de entradas) o dejar de presentarlo como control regulatorio.
9. Sacar `work/r4_pysr/julia_depot` y `venv` de la carpeta de entrega: ~1,14 GB recuperables.
10. Dos manuscritos «preparados, no publicados» según la p20 del seed: no están en esta zona; hay que localizarlos.

## 6. Contraste con AUDITORIA_WEIGHTLAB.md y MATRIZ_INTERACCIONES.csv

**Todo lo de este informe es NUEVO.** `grep -ci` de nena, olfact, OR51, Kuhns, Hopf, Hirao, pEC50, PySR, OLFUCKTORY y CAMBRA sobre `AUDITORIA_WEIGHTLAB.md`, `MATRIZ_INTERACCIONES.csv` y `MATRIZ_INTERACCIONES.md` da **0 coincidencias en los tres**. Las divisiones de la matriz (1. IA, 2. Imagen y fotónica, 3. Inspección industrial, 4. Sensores y telemetría, 5. Información humana, 6. Conciliación remota, Fundamentos comunes) no incluyen olfacción ni farmacología de receptores. No hay nada que marcar como YA ESTÁ ni como CONTRADICE.

Nota de método: la matriz y la auditoría tratan de cuantización de pesos (GPTQ, perplejidad, vocabulario FP16) y mi zona de farmacología de receptores olfativos. Son proyectos distintos del mismo usuario, no versiones del mismo trabajo.

## 7. Material de terceros presente (no leído como hallazgo propio)

Hay suplementos y artículos editoriales descargados que **no son trabajo del usuario** y que varias entregas excluyen a propósito del ZIP: `work/r4_review/hopf/jf6c10400_si_001.pdf`, `work/r4_review/secondary/mmc1-3.pdf`, `work/r5_review/sources/jovancevic2017/supplement.pdf`, `work/r5_review/sources/kuhns2019/Ligand_table_final.pdf` y `primary_pmc.html`, `work/r5_external/sources/chom2026/supplement_mmc1-4`, `work/r4_external/editorial_originals/or9q2_*`, `work/r3_external/editorial_originals/bjaf002_supplementary_material.docx`, `work/comparison/sources/lorax_iclr2026.pdf` y su suplemento, `outputs/NENA76_TRIPLE_KIT/pharmacology/billesbolle/peer_review.pdf`, `work/data_audit/mendeley_page.html`. Dejo constancia de que están y de sus rutas; no los he usado como evidencia.

## 8. Lo que no he leído, y por qué

- **Los seis .pptx finales** (hasta 9,15 MB cada uno) y los `*.inspect.ndjson`: he leído la extracción de texto del seed y del investor (`work/references/seed_pdf.txt`, `investor.txt`), las notas de negocio y los JSON de validación, que cubren el contenido. Abrir el XML de 29 diapositivas × 6 variantes no aportaba cifras nuevas.
- **`work/r4_pysr/julia_depot` y `venv`** (~1,14 GB, 9.231 archivos): dependencias de PySR/Julia, código de terceros.
- **Los PDF de terceros de la sección 7**: material editorial de otros autores.
- **Los CSV y NPZ grandes de resultados** (`full_data.csv` 17,3 MB, `train_df.csv` 15,2 MB de M2OR, curvas, predicciones por fold): he mirado el propósito y los resúmenes métricos, no fila a fila. Sí he contado filas y recalculado las cifras de la sección 3.2.
- **Las imágenes y fuentes tipográficas** del deck (341 PNG, 57 TTF) y los `.ji`/`.dylib` precompilados.
- **No he abierto** ningún `auth.json`, `.env` ni archivo de credenciales; tampoco apareció ninguno en el recorrido.
- No he ejecutado nada de `Documents/Codex`, `~/.codex` ni `~/Desktop`, ni los `verify_delivery.py` / `reproduce_frozen.py` de las entregas. Mis comprobaciones son lecturas y recuentos con Python aislado (`-I`) desde el intérprete indicado.
