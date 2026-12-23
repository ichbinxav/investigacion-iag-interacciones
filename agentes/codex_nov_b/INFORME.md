# Codex 2026-11-06 — informe de lectura (agente codex_nov_b)

Zona asignada: `/Users/xavimartinezcontero/Documents/Codex/2026-11-06` (solo lectura).
Fecha de lectura: 23 de diciembre de 2026. Nada se ha modificado, movido ni ejecutado en esa carpeta.

**Lo que hay, en una frase:** toda la carpeta es **OLFUCKTORY** (olfacción computacional) en tres piezas:
(1) el repositorio histórico `h14` con la biblioteca de datos, los modelos «Brain/nariz» y sus veredictos;
(2) el laboratorio de diseño de experimentos **H14** (mínimo de datos, universos sintéticos de ingeniería);
(3) la **plataforma nueva `olfucktory-next`** (reescritura desde cero, fases 1–3, con CI remota verde).
Además, dos entregables documentales: **Sprint 0 v1.2** (especificación congelada) y la **auditoría de
procedencia OWN de H18** (derechos de 24.526 etiquetas de olor). No hay nada de WeightLab, CAMBRA,
AQUA, TRACE ni Interacciones en esta zona.

---

## 1. Inventario (sin `node_modules`, `site-packages`, `.git`, `.venv*`, cachés)

Con esas exclusiones: **7.183 archivos, 1.327,7 MB**. Duplicados exactos por SHA-256: **271 archivos,
7,8 MB** (casi todos dentro de `h14/var`, copias de manifiestos y de los mismos crudos en dos stagings).
Con los 23 entornos virtuales y cachés que se excluyen, la carpeta entera pesa **4,9 GB**.

| Grupo (ruta bajo `/Users/xavimartinezcontero/Documents/Codex/2026-11-06/new-chat/`) | Archivos | MB | Qué es |
|---|---:|---:|---|
| `h14/var/` | 4.406 | 1.015,0 | Datos y modelos fuera de git: staging de ~90 fuentes de terceros, informes de modelos, benchmarks |
| `h14/data/` | 87 | 154,9 | `codex_backup` (20 ZIP de relevo), `warehouse`, `warehouse_tdm` |
| `h14/olfucktory/` | 1.159 | 91,6 | Núcleo del proyecto histórico: código, `ESTADO.md`, `VEREDICTOS.md`, `spec_v1.4.0/`, 368 evidencias |
| `outputs/h18_own_provenance/` | 8 | 27,7 | Auditoría de derechos de H18 (JSONL de celdas y observaciones + scripts) |
| `deliverables/` | 16 | 11,7 | 8 ZIP + 8 bundles git de `olfucktory-next` v0.2.0 → v0.6.0 |
| `olfucktory-next/docs/` | 257 | 6,6 | ADRs, informes de fase 1/2/2.5/3, evidencia (logs, JSON de CI) |
| `OLFUCKTORY_SPRINT_0_v1/` | 28 | 4,3 | Paquete documental Sprint 0 v1.2 (HTML/JSON) + Master congelado |
| `h14/tests_olfucktory_unit/` | 470 | 3,3 | Pruebas unitarias aisladas del repo histórico |
| `h14/scripts/` | 357 | 2,7 | `leonardo/` (sbatch del HPC), `analisis/`, `library_merge_mac/` |
| `olfucktory-next/` (src+tests+schemas+dist) | ~300 | 7,2 | Paquete Python 3.11 de la plataforma nueva |
| `new-chat-2/` | 0 | 0 | **Vacía** (solo `work/` y `outputs/` sin archivos) |

Material de terceros descargado (se declara, no se resume como trabajo propio): `h14/var/olfucktory/staging/*`
y `downloads/*` contienen crudos y tablas de Pyrfume, M2OR/M2iOR, Kaggle, Zenodo, Dryad, DANDI, ORD,
pathway/Rhea/ENZYME, hORMdb, OSF (LikeWant), FooDB, etc.; `work/h18_own/` contiene cuadernos de OpenPOM
y el `leffingwell_readme.pdf` (468 KB) de Pyrfume. Son fuentes ajenas, con sus licencias, no redacción propia.

---

## 2. Documentos leídos enteros (los finales y de traspaso)

| Ruta | Qué es |
|---|---|
| `new-chat/h14/README_OLFUCKTORY.md` | Mapa del repo y «reglas de la casa» |
| `new-chat/h14/olfucktory/ESTADO.md` (61 KB) | Estado científico con cifras (cuerpo 2-nov, biblioteca remedida 4-nov) |
| `new-chat/h14/olfucktory/VEREDICTOS.md` | Vivo/muerto/sin juzgar de 27 sistemas |
| `new-chat/h14/olfucktory/AUDITORIA_MEZCLAS.md` | Auditoría de los tres benchmarks de mezclas |
| `new-chat/h14/olfucktory/ESTADO_HECHO_PENDIENTE_20261104.md` | Hecho / en curso / pendiente por bloques A–E |
| `new-chat/h14/olfucktory/MASTER_TODO_VISION.md` | Lista maestra hasta la «ultimate vision» (B1–B9, puertas G0–G8) |
| `new-chat/h14/olfucktory/ACCIONES_USUARIO.md` | Lo que depende del usuario (descargas, permisos, decisiones) |
| `new-chat/h14/docs/handoffs/2026-11-03/*.md` (3) | Handoff de pausa, auditoría de las 50 misiones, estado de Codex |
| `new-chat/h14/olfucktory/spec_v1.4.0/tasks/RELEVO_UNIFICADO_20261104.md` | Relevo Claude↔Codex unificado |
| `new-chat/h14/olfucktory/h14/{README.md,STATUS_V03.md,INTEGRACION_H13_H14S.md,PRINCIPIOS.md}` | Laboratorio H14 |
| `new-chat/olfucktory-next/{README.md,CHANGELOG.md}` + `docs/phase3/{FINAL_RECOMMENDATION,EVALUATION_REPORT,COMPATIBILITY_REPORT,RISKS_OPEN,PILLAR_COVERAGE}.md` | Plataforma nueva y cierre de fase 3 |
| `new-chat/outputs/h18_own_provenance/AUDITORIA_OWN_H18_R.md` | Procedencia y derechos de OWN para H18-R |
| `new-chat/OLFUCKTORY_SPRINT_0_v1/LEEME.txt` + `INTEGRITY_MANIFEST.json` | Alcance real del paquete Sprint 0 |
| `new-chat/h14/olfucktory/spec_v1.4.0/{README.md,RESULTS_AND_LIMITATIONS.md,VERIFICATION_REPORT.md}` + `registers/REVISION_USUARIO_2026-11-02.md` | Paquete documental 1.4.0 y revisión de licencias |

Leídos por tramos o en sus partes de resultados: `h14/foundation/README.txt` (visión 2.0, 9 bloques),
`spec_v1.4.0/tasks/evidence/{PRIMER_PANEL_20261104.md, BRAIN_FINAL8_20261105.md, MAPA_COBERTURA_20261105.md,
DERECHOS_LINAJE_20261105.md}`, `olfucktory-next/docs/phase3/INDEPENDENT_ADVERSARIAL_REVIEW.md`.

---

## 3. Hallazgos con cifra

«Demostrado» = medido contra control con intervalo que excluye el cero. «Medido» = hay número real pero
sin control que lo valide o con intervalo que cruza el cero. «Comunicado» = lo dice el documento y no hay
dato en esta carpeta para comprobarlo.

### 3.1 La conclusión de fondo del proyecto histórico

| Hallazgo | Cifra | Etiqueta | Archivo |
|---|---|---|---|
| El cuello de botella no es la arquitectura: es medir | 5 intentos de capa de receptor fracasan; 3 codificadores químicos preentrenados no ganan a Morgan en ningún eje | demostrado (cada uno con su control) | `h14/olfucktory/VEREDICTOS.md` |
| Techo humano: dos paneles independientes coinciden 0,748 AUC; el mapa propio llega a 0,625 | captura el **47 %** de la señal alcanzable | medido (54 moléculas, 22 ejes; intervalos anchos) | ídem |
| Línea base percepción desde estructura | AUC mediana **0,626** frente a 0,590 del vecino Tanimoto; **7 de 20 ejes** ganan a los cuatro controles | demostrado (en esos 7 ejes) | `h14/olfucktory/ESTADO.md` |
| Volatilidad medida mejora el detector «¿huele?» | AUC **0,925 → 0,940**, pareado +0,0155 [+0,008, +0,024] | demostrado | ídem |
| La dosis aporta en la nariz | AUC 0,710 → **0,731** [0,716–0,744]; dosis sola 0,541 | demostrado | ídem |
| Potencia (EC50) dentro de un mismo ensayo | `Luc|H3A` +0,150 [+0,083, +0,225]; `Luc|HEK` +0,117 [+0,023, +0,265] | demostrado (2 de 3 sistemas) | ídem |
| Potencia con EC50 de 42 publicaciones mezcladas | 9 variantes y **ninguna** gana a una constante (1,029) | demostrado en negativo | ídem |
| Ruido de etiqueta entre laboratorios | dos publicaciones de la misma pareja difieren **0,749 log10** de mediana (×5,6); 34 % más de ×10 | medido | ídem |
| MolOR (Microsoft) con sus pesos | AUC 0,874 sobre 9.278 pares suyos; con proteínas nuevas 0,767 frente a **0,829 del control tonto** (−0,117 [−0,398, +0,066]) | medido (sin potencia: 27 positivos) | ídem |
| Perfiles sintéticos de MolOR como entrada | ganancia sobre su placebo **+0,002 [−0,030, +0,035]** → no cuenta | demostrado en negativo | ídem |
| consOR (primer examen limpio del proyecto) | nariz propia **+0,346 [−0,282, +0,791]**, a favor en el 89 % | medido (11 ligandos, no demuestra) | ídem |
| Redocking con Vina | 6 de 7 complejos, mediana **0,38 Å** (umbral 2,0) | demostrado | ídem |
| Discriminación por energía de acoplamiento | el ligando propio gana su bolsillo **1 de 7** veces = azar | demostrado en negativo | ídem |
| Motor de mezclas | Snitz r 0,547 frente a control de solapamiento 0,78; Ravia 0,201 vs 0,35; Bushdid 0,449 vs 0,62 | medido (el control gana) | `h14/olfucktory/AUDITORIA_MEZCLAS.md` |
| Ponderar mezclas por intensidad | no mejora: Snitz 0,6883 → 0,6884; cobertura completa 42/360, 21/182 y **1/264** pares | demostrado en negativo | ídem |
| 50 misiones (3-nov) | 33 hechas y verificadas, 13 parciales/bloqueadas, 1 en pausa por licencias, 3 sin dato | comunicado con detalle por misión | `h14/docs/handoffs/2026-11-03/AUDITORIA_FINAL_50_MISIONES_2026-11-03.md` |
| Misión 22 (agrupar ayuda) | de 17 ejes, solo **4** sobreviven corrección FDR | demostrado (corrección aplicada) | ídem |
| Misión 48 (aprendizaje activo) | con 60 semillas el criterio **no** gana al azar; el 96 % previo era ruido | demostrado en negativo | ídem |

### 3.2 Biblioteca y cobertura (lo que hay de dato)

| Hallazgo | Cifra | Etiqueta | Archivo |
|---|---|---|---|
| Biblioteca del Mac, medición 4-nov | 570.082 moléculas · 1.678.749 observaciones · 85 fuentes · 3.096 receptores · 618.320 predicciones | comunicado (la DuckDB no está en esta carpeta) | `h14/olfucktory/ESTADO.md` |
| Biblioteca `final8b`, mapa de cobertura 5-nov | 592.330 moléculas · 2.941.364 observaciones · 6.862 receptores · 524 fuentes | comunicado | `h14/olfucktory/spec_v1.4.0/tasks/evidence/MAPA_COBERTURA_20261105.md` |
| Cobertura real del dato | solo **34.460** moléculas (5,8 %) con algo de olor, de ellas **2.237 medido**; 1.028 con valoración humana; 2.746 con umbral; 503 con las tres cosas | medido sobre la biblioteca | ídem |
| Receptores entrenables | **15** receptores humanos con ≥40 positivos y ≥40 negativos (de 255 con ≥5 positivos) | medido | ídem |
| Descriptores | 137 con ≥150 positivos pero **0 entrenables en binario** (sin negativos explícitos); solo **42** con ≥30 positivos de ≥2 fuentes independientes | medido | ídem |
| Conjunto publicable con vocabulario controlado | de 493 a **852** moléculas (no las ~2.600 estimadas) | demostrado (medido tras integrar) | `h14/olfucktory/ESTADO.md` |
| Derechos de lo que se usa (final8) | 216 fuentes aportan el 100 % de 2.941.150 observaciones: 64 candidatas a uso comercial (44,2 % de filas), 152 solo investigación interna, **0 en hold** | medido | `.../evidence/DERECHOS_LINAJE_20261105.md` |
| Conjuntos del titular ingeridos como `owner_asserted_unverified` | Arctander 7.361 filas / Dravnieks 21.024 / Leffingwell 12.869; **595.204 ceros NO escritos** en los dos de palabras | medido | `h14/olfucktory/ESTADO.md` |
| Fuera por restricción expresa | GoodScents, Sisson 2024, NIST WebBook (`ai-train=no`), Dortmund, datos procesados de DREAM 2025 | comunicado con la cita de cada condición | `h14/README_OLFUCKTORY.md`, `ESTADO.md` |

### 3.3 Auditoría de derechos de H18 (la pieza más autocontenida y comprobable)

| Hallazgo | Cifra | Etiqueta | Archivo |
|---|---|---|---|
| Celdas positivas OWN reconstruidas | **24.526** en 4.812 conectividades | demostrado y **verificado por mí** (`wc -l` del JSONL = 24.526) | `outputs/h18_own_provenance/AUDITORIA_OWN_H18_R.md` |
| Observaciones trazadas a archivo y coordenadas | **66.410** | verificado por mí (`wc -l` = 66.410; coincide con `validacion_own_h18.json`) | ídem |
| Reparto por clase excluyente | Leffingwell reconstruible 8.206 · GoodScents sin alternativa 6.514 · OlfactionBase sin fuente primaria 8.048 · unión inconsistente 1.758 | verificado por mí contra `validacion_own_h18.json` | ídem |
| Uso comercial acreditado en las rutas auditadas | **0** (`derechos_comerciales_acreditados: 0`, `modelo_entrenado: false`) | verificado por mí | ídem |
| Fallo de unión de `tabla_034.csv` (índice de fila usado como clave) | 2.141 observaciones ligadas a otra molécula; **1.753 celdas bloqueadas** | demostrado | ídem |

### 3.4 Plataforma nueva `olfucktory-next` (fases 1–3)

| Hallazgo | Cifra | Etiqueta | Archivo |
|---|---|---|---|
| Suite completa de fase 3 | **825 tests** en local (448 de base + 377 nuevos) | verificado por mí (`full_suite_tail.log`: «825 passed») | `olfucktory-next/docs/phase3/REPRODUCTION_REPORT.md` |
| Perfil `core` sin RDKit | **381 passed, 1 deselected** | verificado por mí (`core_profile_real_no_rdkit.log`) | ídem |
| CI remota | 5 trabajos en éxito, Ubuntu 24.04 y macOS 15, 825 tests en ambas | verificado por mí (`ci-corrected-success.json`, `conclusion: success`) | `docs/evidence/phase2_5_remote/` |
| Estudio de universos sintéticos | familia A se recupera casi exacta (RMSE intensidad **0,0018**, umbral 0,0004); en B/C/D el ridge **no** gana a la media en umbral/intensidad/liking (umbral B 1,750 vs 0,833) | verificado por mí contra `universe_study.json` | `docs/phase3/EVALUATION_REPORT.md` |
| Alcance de ese estudio | **60 estructuras** del fixture, 36 de entrenamiento, 9 de prueba, **una semilla** | medido y declarado por el propio documento | ídem |
| Revisión adversarial automatizada | 66 ataques verdes; **19 hallazgos abiertos** reproducidos con test fallido (el #1, alta: un token de solo lectura puede reconfigurar el mundo vivo) | demostrado | `docs/phase3/INDEPENDENT_ADVERSARIAL_REVIEW.md` |
| Decisión | `FINAL_RECOMMENDATION.md`: **CONDITIONAL GO** para fase 4; `docs/phase2_5/ACCEPTANCE.json`: **NO-GO** para fase 3 y «authorization: false» | comunicado (ver §5, matiz) | ambos |

### 3.5 H14 — laboratorio del mínimo de datos (versión 0.3/0.4, 6-nov)

| Hallazgo | Cifra | Etiqueta | Archivo |
|---|---|---|---|
| Universo generado | 10.000 grafos hipotéticos, 11.716 intentos, 1.566 duplicados/catálogo y 150 fuera de masa rechazados, **0 coincidencias** con las 570.082 identidades del catálogo | verificado por mí contra `evidence_v03.json` | `h14/olfucktory/h14/STATUS_V03.md` |
| Fallo de cobertura bajo mecanismo omitido | intervalos nominales del 90 % cubren **100 %** en el caso emparejado y **16,925 %** cuando se omite el mecanismo generador | medido (ingeniería, no humano) | ídem |
| Mejora de Brier con 10 observaciones | emparejado +0,00723 [0,00376–0,01098]; con mecanismo omitido −0,00084 [−0,00356, +0,00175] | medido (exploratorio, sin corrección de multiplicidad) | ídem |
| Censo de receptores | 432 entradas OR en UniProt → 24 pseudogenes aparte → **408 candidatos**, todos con embedding ESM | medido | `h14/olfucktory/h14/README.md` |
| Ensayos sintéticos | 16.000 registros (1.000 pares × 4 dosis × 2 laboratorios × 2 réplicas): 1.204 positivos, 8.385 negativos acotados por dosis, 6.411 desconocidos | medido | `STATUS_V03.md` |
| Integridad del original | 336 archivos protegidos, 0 cambiados, 0 desaparecidos | comunicado (verificador no reejecutado aquí) | `INTEGRACION_H13_H14S.md` |
| Leonardo | job **63638468** enviado (1 CPU, 2 GiB, 5 min); resultado remoto **no recuperado** | comunicado | `STATUS_V03.md` |

### 3.6 Consolidación del Brain y primer panel

| Hallazgo | Cifra | Etiqueta | Archivo |
|---|---|---|---|
| Brain final7/7n/8/8b | **28/28 engines con informe** en los cuatro tags (corrige el «26/28» del encargo); con la regla de ≥2 corridas, los veredictos consolidados quedan en 1 integrado (final7n/final8: `leakage_audit`) y el resto «conservado como negativo» por **falta de réplicas**, no por ciencia | medido | `.../evidence/BRAIN_FINAL8_20261105.md` |
| Primer panel físico (etapa 4) | **96 moléculas** (9 controles positivos, 3 negativos, 84 de test, 12 duplicados ciegos) de un pool de 33.431; preregistro sellado SHA-256 `25dfee47…`; `dispatch_gate` = **no enviable** con 582 defectos | medido y sellado; **no enviado, sin autorización** | `.../evidence/PRIMER_PANEL_20261104.md` |
| Potencia del panel | con 100 moléculas y prevalencia 0,35: AUC real 0,75 → potencia 0,997 (0,95 con Holm); AUC 0,65 → 0,79 / 0,44 | medido (cálculo propio) | ídem |
| Seguridad de las 96 | 14 sin alertas, 82 «sin datos suficientes»; **aptitud humana = pendiente de revisión en todas**; disponibilidad desconocida en todas | medido | ídem |
| Tenacidad (G6) | Hertz-Knudsen c-Harrell 0,6167 frente a **0,80 del control de átomos pesados** (Δ −0,1833 [−0,4167, −0,0078]) → «control_supera» | demostrado en negativo; verificado por mí en `g6_tenacidad.json` | `h14/var/olfucktory/g5_g6_eval/g6_tenacidad.json` |
| Calibración del banco de verdad | 261.910 celdas; AUC macro 0,782; cobertura conformal 0,8999 al nivel 0,9 con **31,6 % de abstención** | medido | `h14/var/olfucktory/truth_benchmark/calibracion_resultados.json` |

---

## 4. Cruce con la auditoría de WeightLab y la matriz de Interacciones

Busqué `weightlab`, `interacciones`, `olfucktory`, `odor`, `h18` y `leffingwell` en
`AUDITORIA_WEIGHTLAB.md` y `MATRIZ_INTERACCIONES.csv` de la carpeta de trabajo.

| Resultado | Detalle |
|---|---|
| **Sin solape** | `AUDITORIA_WEIGHTLAB.md` (cuantización de Qwen2.5-7B, GPTQ-Int4, perplejidad) y la matriz de Interacciones no mencionan OLFUCKTORY ni ninguna de sus cifras. Son proyectos distintos. |
| **NUEVO** (todo lo de §3) | Nada de esta zona está en esos dos archivos; los hallazgos de olfacción son material nuevo para el consolidado. |
| **CONTRADICE** | Ninguna contradicción: no hay afirmación común que comparar. |

Las coincidencias que devolvió `grep` en el CSV son de otras palabras (contexto de cuantización), no de este proyecto.

---

## 5. Lo desfavorable, las contradicciones y las trampas

1. **Dos cifras de biblioteca que no cuadran entre sí y ninguna comprobable aquí.** `ESTADO.md` (4-nov)
   dice 570.082 moléculas / 1.678.749 observaciones / 85 fuentes; el mapa de cobertura (5-nov) dice
   592.330 / 2.941.364 / 524 fuentes sobre `library_final8b_mac.duckdb`; y el propio `ESTADO.md` avisa de
   que **la copia de Leonardo diverge** (570.337 / 1.596.940 / 86 + FooDB Content con 5.691.011 filas) y
   que **no hay fusión**. Ninguna DuckDB está en esta carpeta: todas estas cifras son *comunicadas*.
2. **Decisión de fase 3 en dos sentidos.** `docs/phase3/FINAL_RECOMMENDATION.md` dice «CONDITIONAL GO»
   (para fase 4) y `docs/phase2_5/ACCEPTANCE.json` dice `"decision": "NO-GO"`, `"authorization": false`
   para fase 3. Se pueden leer como compatibles (fase 3 no autorizada, fase 4 condicionada), pero quien
   cite «GO» sin el matiz estará exagerando.
3. **19 hallazgos de seguridad abiertos** en la plataforma nueva, uno de severidad alta, con tests que
   fallan a propósito. La revisión es de un modelo automatizado, **no humana ni de terceros** (riesgo P3-R3).
4. **El estudio de universos no es un benchmark.** 60 moléculas, 36 de entrenamiento, 9 de prueba, una
   semilla, y la misma semilla para las cuatro familias: el propio informe dice que no separa familia de semilla.
5. **Contradicción de licencias sin resolver (en pausa por orden del usuario).** `nose.py` registra
   `aportado:leffingwell/arctander/dravnieks` en el modelo entrenado pese a estar como EXCLUDED en
   `provenance.py`. Consta como «hallazgo crítico, NO tocar sin orden explícita» en el handoff del 3-nov.
6. **Nada de lo «cerrado y verificado» estaba en git** a 3-nov; ~245 commits locales sin push a 4-nov.
   Riesgo declarado de pérdida: la biblioteca del Mac (~419 MB entonces) **sin copia verificada** y código
   no versionado en copia única.
7. **Trampas operativas serias que hay que respetar:** no ejecutar `pytest` en la raíz ni sobre `tests/`
   del repo histórico (su `conftest` hace DROP SCHEMA/TRUNCATE sobre Postgres); los importadores escriben
   en la biblioteca real; `var/pgdata` en `genesis-discovery` parecía una base de datos real y se dejó
   aparte a propósito.
8. **Seis afirmaciones del proyecto resultaron falsas y todas nacieron «en la costura»** entre dos piezas
   (dos numeraciones de residuo, dos escalas de panel, dos vocabularios, dos niveles de derechos): el
   indicador de panel que daba −0,9535 con «cálido», la fuga total de `brain_v2` (73 moléculas de prueba
   todas en el entrenamiento → quedan 6 y el resultado «deja de ser estimable»), el relleno `0` tomado por
   molécula en Bushdid (80 de 264 pares), el acoplamiento contra la subunidad G en vez del receptor, el
   control del bolsillo que era un identificador de receptor, y el 0,536 filtrado del aprendizaje activo.
9. **Los veredictos del Brain consolidado son más severos que los mecánicos por falta de réplicas**, no
   por evidencia: una sola semilla, sin tronco v2. No leer «conservado como negativo» como resultado científico.
10. **Sprint 0 no es una auditoría ni código.** Su propio LEEME dice: 0.1–0.8 documentales, 0.9 reconocimiento
    focalizado, 0.10–0.12 pendientes, 33 casos de aceptación **ninguno ejecutado**, y el recuento de
    «103/107 minipasos» **no es recontable** (el listado completo no está ni en el adjunto ni en el repositorio).
11. **El paquete documental 1.4.0 es documentación**: «no se han adquirido reseñas, comprado licencias,
    contactado proveedores ni entrenado modelos»; M131–M280 siguen sin definición de fuente.
12. **La revisión de licencias del usuario está «DECLARADA, NO VERIFICADA»** para 17 fuentes; varias
    editoriales reservan expresamente el entrenamiento de IA (Elsevier, ACS con acuerdo TDM aparte).
13. **El dato con el que se mide cualquier modelo está sesgado y es escaso:** 0 descriptores entrenables en
    binario por falta de negativos explícitos, 15 receptores con datos suficientes, 42 descriptores con dos
    fuentes independientes. Cualquier AUC alto sobre este inventario merece desconfianza.

---

## 6. Pendientes que el proyecto deja escritos

- **Un solo trabajo final de aplicación a la biblioteca** (estructuras, expresión + Olender, ORnetwork/iOBPdb,
  KFO, intake de Codex) → `candidate_final3`; y reentrenar el Brain encima con los parches P1–P5.
- **Fusionar las dos bibliotecas divergentes** (Mac y Leonardo) y decidir el respaldo: hoy no hay copia verificada.
- **Nariz contextual** (receptor × molécula × dosis/protocolo) en vez de «algún positivo»: `nose_v3` agrega mal 415 pares.
- **Reentrenar MolOR apartando las seis subfamilias donde el control tonto flaquea** (OR8D, OR2M, OR2W, OR52D, OR1M, OR5K): es la prueba que decide, y son seis entrenamientos suyos, no otra matriz.
- **Antagonismo: 0 filas en la biblioteca.** Entrarían ~86 (ChEMBL 62 + Kanemaki 24); Pfister 2020 (~8.000 pares) está fuera por ND.
- **Valoraciones individuales de Keller** (1.430.000 filas de 55 personas) en disco sin ingerir.
- **Cerrar el primer panel**: elegir laboratorio, revisión de seguridad y ética, registrar externamente el hash del preregistro antes de medir.
- **Recuperar el resultado del job 63638468 de Leonardo** y decidir si se envía H14 v0.3/0.4.
- **Repetir la CI sobre el commit final** y cerrar los 19 hallazgos abiertos antes de hablar de GO.
- **Catálogo molecular mayor y nivel 4 de datos** para que los estudios de fase 3 dejen de ser infraestructura.
- **Decisiones del usuario pendientes:** TGSC, cuarentena de las 134 filas de `keller2016_dosis`, niveles de evidencia en `final4`, Lots of SMILES (Enamine), y el push a GitHub.

---

## 7. Lo que NO he leído, y por qué

- **Las especificaciones completas `spec_v1.4.0/markdown/01–13`** (≈530 KB de texto normativo): leí README,
  RESULTS_AND_LIMITATIONS y VERIFICATION_REPORT, que es donde está el alcance real. El cuerpo es requisitos, no resultados.
- **`MASTER_TODO_COMPLETO.md` (761 KB), `MASTER_TODO.md` (138 KB), `TAREAS.md` (971 KB), `MICROTAREAS.md` (3,5 MB)**
  y sus gemelos HTML (15,5 MB cada uno): listas de tareas generadas, no informes. Leí la vista destilada (`MASTER_TODO_VISION.md`).
- **La mayoría de las 368 evidencias de `spec_v1.4.0/tasks/evidence/`**: leí las 4 más decisivas y el índice completo de nombres.
- **`ANEXO_CAPACIDADES_v1_2.md` (52 KB) y `REGISTRO_MISIONES.md` (61 KB)**: solo índice.
- **Los 8 ZIP de `deliverables/` y los 20 de `h14/data/codex_backup/` (~150 MB)**: no se descomprimen (orden de no
  escribir en disco); su contenido es, por nombre y por los informes, el mismo código y datos ya leídos sin comprimir.
- **Los crudos de terceros de `h14/var/olfucktory/staging/` (~1 GB, 3.039 archivos solo en `pathway`)**: material ajeno;
  miré estructura y manifiestos, no contenido.
- **Los JSONL de la auditoría H18 (25 MB)**: conté líneas y leí las primeras filas y el JSON de validación; no los 24.526 registros.
- **El código fuente** (4.531 `.py`): leído por propósito a través de los informes, no línea a línea.
- **No abrí** ningún `auth.json`, `.env`, credencial ni clave; tampoco busqué en ellos.
