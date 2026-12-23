# Codex noviembre, mitad 1 — OLFUCKTORY (H18 / MolOR)

Agente: codex_nov_c1. Zona asignada: `/Users/xavimartinezcontero/Documents/Codex/2026-11-07` y `2026-11-08`, mitad 1 (líneas impares).
**Aviso de zona: `/Users/xavimartinezcontero/Documents/Codex/2026-11-08` NO EXISTE.** Los días presentes en `Documents/Codex` son 2026-11-01 … 2026-11-07, 2026-11-09, 11-10, 11-11, 11-15, 11-16, 11-30. Por tanto toda mi zona efectiva es 2026-11-07.
Todo en modo solo lectura. No se ha modificado, movido ni ejecutado nada de `Documents/Codex`.

## 1. Inventario (sin node_modules, site-packages, .git, .venv, cachés)

| Métrica | Valor |
|---|---|
| Archivos | 7.186 |
| Bytes | 7.763.901.500 (7,76 GB) |
| SHA-256 únicos | 7.044 |
| Duplicados exactos | 142 archivos, 12.948.611 bytes |

Dos subproyectos dentro del día:

| Carpeta | Archivos | Tamaño | Qué es |
|---|---:|---:|---|
| `referenced-chatgpt-conversation-this-is-an/` | ~4.100 | ~4,26 GB | Auditoría OLFUCKTORY + exámenes H18/MolOR + piloto de 200 moléculas |
| `referenced-chatgpt-conversation-this-is-an-2/` | ~3.100 | ~3,50 GB | Recopilación de 39 fuentes públicas de olfato (ChEBI, PubChem, COCONUT, portales) |

Mayores bloques: `work/piloto200` 3.969 MB (391 archivos, embeddings/cachés de inferencia), `outputs/OLFUCKTORY_fuentes_2026-11-07` 3.397 MB (2.636), `work/publico` 185 MB (pesos y corpus públicos), `work/portales` 71 MB, `work/github` 60 MB (`remoto_evidencia.json`, 37,5 MB).

Tipos: 2.915 `.gz`, 1.994 `.json`, 718 `.html`, 504 `.txt`, 378 `.npy`, 197 `.log`, 130 `.csv`, 105 `.py`, 58 `.pdf`, 23 `.zip`, 11 `.md`.

## 2. Qué es cada cosa (rutas exactas)

Raíz A = `/Users/xavimartinezcontero/Documents/Codex/2026-11-07/referenced-chatgpt-conversation-this-is-an`
Raíz B = `/Users/xavimartinezcontero/Documents/Codex/2026-11-07/referenced-chatgpt-conversation-this-is-an-2`

| Ruta | Contenido |
|---|---|
| `A/outputs/auditoria_olfucktory/INFORME.md` | Auditoría de solo lectura de H18 y MolOR (22.375 B). Informe maestro del día. |
| `A/outputs/piloto200/INFORME_PILOTO.txt` + `ADENDA_PREVIA_ANALISIS.md` + `resultados.json` | Piloto preregistrado de 200 moléculas: ¿añadir perfiles MolOR mejora H18? |
| `A/outputs/examen_H18/INFORME_H18.txt` + `resumen.json` | Examen A: 400 moléculas reservadas de H18, seis comparadores. |
| `A/outputs/examen_MolOR/INFORME_MolOR.txt` | Examen B: independencia de MolOR frente a mediciones experimentales. |
| `A/outputs/aciertos_piloto200/` | Desglose por molécula/descriptor de aciertos H18 vs H18+MolOR. |
| `A/outputs/ciegas400/` | Cobertura de respuestas humanas y negativos de receptor para las 400 ciegas. |
| `A/work/publico/weights/` | 3 checkpoints MolOR de Zenodo (`.pth`), con MD5/SHA-256 verificados. |
| `A/work/publico/microsoft_olfaction/` | Código y corpus M2OR oficiales (commit 0b8bd71…). Material de terceros. |
| `A/work/piloto200/` | Scripts (`preparar.py`, `inferir.py`, `evaluar.py`, `aciertos.py`) + cachés ESM. |
| `B/outputs/OLFUCKTORY_fuentes_2026-11-07/` | Recopilación de 39 enlaces: LEEME, INDICE_GENERAL, inventarios, manifiestos. |
| `B/work/WORK_STATUS.txt` | Diario de trabajo en inglés telegráfico de la descarga masiva (8.610 B). |
| `B/work/portales`, `B/work/articulos`, `B/work/odor_resume` | Páginas y PDF descargados de terceros (ver §6). |

## 3. Hallazgos con cifra

Etiquetas: **[D] demostrado** = verificado aquí contra datos incluidos; **[M] medido** = calculado en el trabajo original y con archivos de respaldo presentes; **[C] solo comunicado** = cifra de un informe o adjunto sin respaldo reproducible en la carpeta.

### 3.1 Piloto de 200 moléculas: el resultado es NEGATIVO
Fuente: `A/outputs/piloto200/INFORME_PILOTO.txt`, `resultados.json`.

| Brazo | AUROC macro (30 descriptores) | Cambio vs H18 | IC95% del cambio |
|---|---:|---:|---|
| H18 solo | 0,795843 | 0 | — |
| H18 + corrector sin MolOR | 0,780269 | -0,015574 | [-0,02142, -0,00625] |
| H18 + química Morgan | 0,778128 | -0,017715 | [-0,02517, -0,00690] |
| H18 + aleatorio (8 gaussianas) | 0,752195 | -0,043648 | [-0,05918, -0,02787] |
| H18 + MolOR barajado (perm. 1) | 0,752075 | -0,043768 | [-0,05537, -0,03224] |
| **H18 + MolOR** | **0,732497** | **-0,063346** | **[-0,07592, -0,04355]** |
| MolOR solo | 0,507219 | -0,288624 | [-0,32258, -0,22992] |

- [M] `robust_improvement=false`; las **10 puertas de decisión del preregistro fallan todas** (`gates` en `resultados.json`).
- [M] Solo **1 de 30** descriptores primarios mejora (`positive_descriptors: 1`); los 100 barajados tienen media 0,746905 y p95 0,758335; cola empírica 0,950495.
- [M] Diseño: 200 moléculas, 378 receptores, 75.600 pares inferidos, 83 grupos de andamio, 5 repeticiones × 2 subdivisiones, bootstrap pareado de 2.000, penalización 1, PCA 8.
- [D] `seleccion_200_verificada.csv` tiene exactamente 200 filas; `detalle_200_moleculas.csv`, 200 filas.
- [M] Control de calidad: error máximo de AUC independiente 1,11e-16; 0 fallos del optimizador; gradiente máximo 5,08e-05; ajuste del corrector con entre **7 y 37** moléculas (limitación de potencia grande, reconocida).
- [M] Cotejo de la inferencia optimizada con el forward oficial: error máximo en logit 0,000007153 (4 moléculas × 2 receptores).
- Checkpoint usado: SHA-256 `b64420db…b2d98`; protocolo `db758fe6…fbf3c6`; adenda `21098cd9…37f67d`.

### 3.2 Examen A — 400 moléculas reservadas de H18
Fuente: `A/outputs/examen_H18/INFORME_H18.txt`, `resumen.json`, `metricas_globales.csv`.

| Variante / modelo | Completas | Parciales | Sin acierto | Precisión micro | Recall micro | AUROC (16 desc.) |
|---|---:|---:|---:|---:|---:|---:|
| primario GNN_ens | 11 | 345 | 44 | 0,335948 | 0,713889 | 0,871930 |
| primario RF | 45 | 211 | 144 | 0,679211 | 0,350926 | 0,867119 |
| primario LR | 4 | 354 | 42 | 0,323207 | 0,709259 | 0,864713 |
| ampliado GNN_ens | 0 | 369 | 31 | 0,181743 | 0,811111 | 0,857839 |
| ampliado RF | 32 | 258 | 110 | 0,429817 | 0,456481 | 0,845047 |
| ampliado LR | 2 | 358 | 40 | 0,182366 | 0,785185 | 0,839422 |

- [D] Las tres fuentes (informe, `resumen.json`, `metricas_globales.csv`, `outputs/ciegas400/resumen_aciertos_H18.json`) coinciden en 11/345/44 y AUROC 0,871930.
- [D] `metricas_400_moleculas.csv` tiene 2.400 filas = 400 × 6 comparadores, como declara el informe.
- [M] Referencia: 1.080 descriptores listados y 20.920 no listados sobre 22.000 celdas; **negativos experimentales explícitos: 0**.
- [M] Independencia molecular: intersección de las 400 con las 3.186 de entrenamiento primario = 0; con las 6.480 = 0. Pero comparten fuente (GoodScents/Leffingwell), 50 andamios cíclicos con el primario y 53 con el ampliado.
- [M] AUROC calculable en 52/55 descriptores; Tomato, Cooling y Ozone no tienen positivos.
- [M] Cruce adicional: 70/400 conectividades con algún registro psicofísico y 50/400 con al menos una medición numérica de un descriptor de los 55.
- [M] Leonardo (HPC): 3.190 archivos en el árbol H18, 2.391 NPZ, 14 fragmentos finales idénticos byte a byte al Mac. **No se encontró ningún checkpoint H18** (.pt/.pth/.ckpt/.joblib/.pkl/.safetensors) en las rutas revisadas: la ruta ejecutada entrena en memoria y guarda predicciones.

### 3.3 Examen B — MolOR frente a mediciones experimentales: NO ESTABLECIDO
Fuente: `A/outputs/examen_MolOR/INFORME_MolOR.txt`, `resumen_examenes_independientes.csv`.

- [M] Conclusión declarada: no hay cifra válida de aciertos, AUROC o F1 de generalización independiente. La fila `MolOR_independiente` de `resumen_examenes_independientes.csv` pone `NO_CERTIFICABLE` / `NO_ESTABLECIDO` en todos los campos.
- [M] Corpus público auditado: 46.563 filas, 45.536 pares únicos, 543 moléculas por clave completa (542 conectividades), 1.237 secuencias, 2.900 positivos y 43.663 negativos.
- [M] Evaluaciones previas recuperadas, todas con **100 % de pares ya presentes en el corpus público**:

| Conjunto | Pares | Positivos | AUROC | AP | Pares en corpus |
|---|---:|---:|---:|---:|---|
| scaffold | 4.343 | 416 | 0,945203 | 0,690927 | 4.343/4.343 |
| OR2M | 699 | 37 | 0,925451 | 0,655038 | 699/699 |
| OR2W | 739 | 309 | 0,894148 | 0,839553 | 739/739 |
| OR5K | 496 | 33 | 0,990314 | 0,909099 | 496/496 |
| OR1M | 73 | 5 | 0,764706 | 0,340635 | 73/73 |

- [D] `oficial_metricas_auditadas.csv` confirma esos AUROC recalculados y que coinciden con el adjunto a 3 decimales (`auroc_matches_3dec=True` en `p_det`).
- [C] Los IC95 del adjunto (p. ej. scaffold [0,917, 0,965]) **no se han reproducido**: `ci_status = reported_in_attachment_not_reproduced_no_saved_bootstrap_provenance_found`.
- [M] Reentrenado propio: AUROC `p_det` 0,639622 (AP 0,170839), `CONTINUAR=false`; en cobertura primaria del 30 %, AUROC 0,565501 con prevalencia 0,034536.
- [D] Candidatos de prueba independiente (`pruebas_ABC_candidatas.csv`): en Emter estricto la categoría A son 4 pares (3 positivos, 1 negativo); China 2026 aporta 17 pares A y 17 B, **todos positivos, sin negativos**; Ajinomoto 65 A y 17 B, todos sin etiqueta binaria utilizable. `Emter_nativos_sin_mezclas.csv` tiene exactamente 10 filas (9 positivos, 1 negativo), como dice el informe.
- [M] Control aritmético: en el Emter estricto, predecir «todo positivo» ya da 9/10 aciertos, recall 1, precisión 0,9.

### 3.4 Auditoría maestra de OLFUCKTORY
Fuente: `A/outputs/auditoria_olfucktory/INFORME.md` y tablas.

- [D] Cruce con el corpus MolOR: **380 exactas, 59 solo conectividad, 6.041 ausentes** sobre 6.480 (igual en la versión ponderada; `resumen_cruce.json` y `qa_cruce.json` lo confirman, con control independiente por SMILES recalculado y 0 filas discrepantes).
- [D] En el primario de 3.186: 312 exactas, 53 conectividad, 2.821 ausentes.
- [D] `coincidencias_trazables.csv` tiene exactamente 11.801 filas y `qa_cruce.json` declara `trace_complete` con 11.801 vistas, 0 faltantes y 0 extra. Son relaciones muchos-a-muchos sobre cinco corpus, no 11.801 moléculas.
- [D] Inventario local: **4.554 rutas** y la suma de la columna `bytes` da exactamente **2.490.618.099**, igual que el informe y que `resumen_local.json`.
- [D] GitHub: `inventario_github.csv` tiene 345 entradas con **325 `git_blob_sha1` únicos y 325 SHA-256 únicos**; `ramas_github.csv` tiene **12 ramas** (el inventario relevante solo cubre 10 de ellas).
- [D] Etiquetas: primario 3.186×55 con 8.752 unos y 166.478 ceros; ampliado 6.480×55 con 30.052 unos y 326.348 ceros (`resumen_local.json` coincide con el informe). Máscaras auxiliares: PM 3.733 observados / 15.707 ausentes; RM 4.265 observados (1.017 positivos + 3.248 negativos explícitos) / 300.295 ausentes.
- [D] Pliegues: `verificacion_pliegues.csv` muestra 0 discrepancias con semilla de partición 0 en las cuatro combinaciones y 0 grupos cruzando pliegues; las semillas 1 y 2 son recálculos **hipotéticos** (2.517, 2.557, 2.028, 2.519, 5.122, 5.165, 4.378… desajustes), no la partición usada.
- [M] Verificaciones de integridad: 36 comprobaciones de manifiesto, 29 miembros del ZIP, 11 archivos de pesos, todos OK; 16 OOF reconstruidos desde 80 fragmentos `partes/cv_*.npz`.
- [D] Pesos: los tres `.pth` de Zenodo tienen MD5 publicado coincidente (`checksum_ok: true` en `weights_manifest.json`); el oficial es `b64420db…`.
- [M] Pred-O3: la tabla S1 descargada tiene 5.998 filas (SHA-256 `544c9de9…`) aunque el artículo declara 5.802 compuestos; cruce con H18: 3.826 exactas, 308 conectividad, 2.346 ausentes.
- [M] CosIng 36.046 registros; GoodScents 42.225/42.233 páginas de `/data/`, 583/583 de `/odor/`, 48.253/48.325 de `/supplemental/`; Ventós 2.207 fichas y solo 59 PDF (cuota anónima agotada); Flavornet 734 fichas.
- [D] Recopilación en la nube: `RESUMEN_VERIFICACION.json` declara 4.948 archivos y 70.677.357.633 bytes en OneDrive, con SHA-256 en 2.681 de ellos y quickxor en los 4.948.

## 4. Lo desfavorable (hay que decirlo)

1. **El piloto fracasa en todas las puertas.** Añadir MolOR a H18 empeora el AUROC macro en -0,0633 y queda por debajo incluso de características aleatorias y del propio MolOR barajado. `A/outputs/piloto200/resultados.json`.
2. **MolOR solo es azar** para esta tarea: AUROC 0,507219 como corrector de etiquetas. Mismo archivo.
3. **No existe examen independiente de MolOR.** Falta el manifiesto de entrenamiento/validación/test del checkpoint; los cinco NPZ de evaluación **no llevan el SHA-256 del checkpoint productor ni comando ni manifiesto de job**: el nombre `unweighted_*` no es enlace criptográfico. `A/outputs/examen_MolOR/INFORME_MolOR.txt`.
4. **Los AUROC altos (0,945 scaffold) se miden sobre pares 100 % presentes en el corpus público.** No prueban contaminación, pero tampoco generalización.
5. **Contradicción en la publicación de MolOR**: `source_audit.json` registra que el resumen del artículo afirma que no hay solapamiento molecular mientras los resultados declaran 426 coincidencias de SMILES canónico, que es justo el solapamiento literal observado en los CSV descargados. También: Zenodo describe 90/10 para las matrices sin ponderar mientras el checkpoint descargable sin ponderar se describe como 80/10/10.
6. **Preprocesado incoherente entre evaluaciones históricas**: la variante N01 registra `max_node_len=98` mientras el cargador oficial M2OR deriva 22 en este corpus; sus probabilidades están recalibradas con Platt cruzado y no sirven como examen del original.
7. **La reproducción de la matriz publicada falla**: diferencia absoluta máxima 10,3503 logits y correlación 0,7101 (informe histórico citado en el examen B).
8. **No hay checkpoints de H18** en ninguna ruta revisada (Mac ni Leonardo): se pueden evaluar las predicciones guardadas, pero no recargar el modelo entrenado ni aplicarlo a moléculas nuevas.
9. **Las 400 «ciegas» ya se habían consultado** antes de este examen y se mostraron en conversación: el propio informe dice que no sería honesto describirlas ahora como un test nunca abierto.
10. **Cero negativos experimentales** en la referencia de las 400 y en las etiquetas H18: un cero significa «no listado en catálogo», no «medido y negativo».
11. **Discrepancia de fechas**: el LEEME del paquete y el preregistro selectivo llevan fecha interna 2026-11-08, posterior al corte de la auditoría (7 de noviembre); se preserva sin corregir.
12. **El ZIP y el CSV de 6.480 están sin commit** en `olfucktory/molor_seleccion/` y no aparecen en los árboles remotos: solo existen en el Mac (`work/github/estado_molor_seleccion_local.txt` lista 37 rutas con estado `??`). El `main` local va 121 commits por delante del remoto.
13. **Interrupción operativa el 7-nov a las ~22:25**: se perdió la subida parcial del volcado SQL de COCONUT (37,88 GB) y hubo que reiniciarla desde cero; una respuesta de estado anterior usó registros obsoletos y se corrigió ante el usuario (`B/work/WORK_STATUS.txt`).
14. **Portales incompletos presentados con claridad, pero incompletos**: ECHA pendiente de aceptar un acuerdo legal (no aceptado, decisión del usuario sin respuesta), Espacenet con CAPTCHA, EssOilDB requiere cuenta académica, ChemExper y ChromDB sin datos, Tapputi tras login, Ventós con cuota de PDF agotada.
15. **`A/work/molor_env/`** es un entorno virtual con ruedas (dgl, torch) dentro del árbol de trabajo: 7,4 MB de `.whl` más el entorno; es peso muerto si se busca reproducir en otra máquina.

## 5. WeightLab / Interacciones

Busqué en toda mi zona (`.md`, `.txt`, `.json`, `.csv`, excluyendo páginas de terceros) los términos `weightlab`, `interacciones`, `cognition zero`, `exl3`, `cifar10h`, `AQUA`, `TRACE`, `CAMBRA`. **No hay nada de WeightLab ni de la matriz de interacciones en 2026-11-07.** Los aciertos fueron subcadenas casuales (`trace_*`, `aqua*` dentro de nombres químicos y de columnas). Único cruce con otros proyectos: `A/work/rutas_candidatas.txt` menciona rutas con «CAMBRA» (15 menciones de `olfucktory`, 15 de CAMBRA en mayúsculas/minúsculas) como rutas candidatas inspeccionadas, sin contenido propio.
Por tanto no procede marcar NUEVO/YA ESTÁ/CONTRADICE contra `AUDITORIA_WEIGHTLAB.md` ni `MATRIZ_INTERACCIONES.csv` desde esta zona.

## 6. Material descargado de terceros (presente, no leído a fondo)

Está y ocupa, pero es material ajeno, no trabajo del usuario:
- `B/outputs/OLFUCKTORY_fuentes_2026-11-07/{ChEBI,PubChem,COCONUT,portales,articulos,alternativas_portales,datasets,datasets_adicionales,recuperados_navegador}/` — volcados y páginas de bases públicas con sus manifiestos.
- `B/work/portales/` (2.425 archivos), `B/work/odor_resume/` (1.172), `B/work/articulos/` (117 archivos, 11,5 MB de PDF).
- `A/work/publico/microsoft_olfaction/` (código y corpus M2OR de Microsoft), `A/work/publico/predo3/` (artículo, suplementos y tablas de Pred-O3), `A/work/publico/weights/` (3 checkpoints de Zenodo).
- 6 artículos PDF y 2 suplementos de estabilidad de fragancias (Wiley FFJ, MDPI Separations, J-STAGE, Hindawi, dos pósters UPO, suplemento RSC).
De todo esto solo he leído los manifiestos, LEEME, índices y recibos, no el contenido científico ajeno.

## 7. Lo que NO he leído

- La mitad 2 del reparto (líneas pares): entre otros `resumen_brazos.csv`, `comparaciones_pareadas.csv`, `control_100_barajados.csv`, `cobertura_descriptores.csv`, `metricas_55_descriptores.csv`, `cruce_6480_moleculas.csv`, `resumen_solapamiento.csv`, `hallazgos_locales.txt`, `hallazgos_github.txt`, `oficial_notas_adenda.txt`, `linaje_pliegues_oof.csv`, `procedencia_inferencia.json`.
- Matrices binarias: `perfiles_MolOR_200.npz`, `predicciones_correctores.npz`, los 378 `.npy`, los `.pth` y los `.parquet` (solo propósito y nombre).
- `A/work/piloto200/cache/` (embeddings ESM, 3,9 GB) y `A/work/github/remoto_evidencia.json` (37,5 MB): se identificó su propósito, no se recorrió el contenido.
- Los 2.915 `.gz` y los ZIP de la recopilación de fuentes: no se descomprimieron (quedan 532 MB libres en disco).
- Contenido científico de las páginas y artículos de terceros (§6).
- `2026-11-08`: no existe.
