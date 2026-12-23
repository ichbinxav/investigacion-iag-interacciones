# Codex, 1–10 de diciembre de 2026 · mitad 2

Lectura de solo lectura. Nada se ha modificado, movido ni ejecutado dentro de
`/Users/xavimartinezcontero/Documents/Codex`. Todo lo escrito está en esta carpeta.

## 1. Qué hay en esta zona

Carpetas existentes en el rango asignado (las demás fechas no existen):

| Carpeta | Tamaño (du) | Qué es |
|---|---:|---|
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-01/referenced-chatgpt-conversation-this-is-an` | 58 MB | Redacción del **Plan Maestro de Implementación OLFUCKTORY v1.0** (13 steps) en Word/PDF, con sus 32 páginas renderizadas |
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-01/new-chat` … `new-chat-6`, `retoma-olfucktory-desde-este-mac-entra` | 0–1 archivo | Vacías salvo una imagen suelta en `new-chat/generated_images/` |
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-02/qui` | 5,0 GB | **El grueso de todo**: auditoría global de OLFUCKTORY, reparación, validación computacional, publicación en GitHub, Mac/Leonardo |
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-03/como-harias-el-llm-x20-olfucktory` | 39 MB | Solo caché de compilación Swift (`swiftcache/`, 25 `.swiftmodule` + 42 `.pcm`) y `swift-build.log` **de 0 bytes**. No hay ningún resultado de la idea «LLM x20» |
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-04/new-chat`, `2026-12-09/new-chat` | 0 B | Vacías |

Inventario (sin `node_modules`, `site-packages`, `.git`, `.venv`, `__pycache__`, cachés):

- 28.972 archivos, 4.531.449.943 bytes.
- Únicos por SHA-256: **10.004 archivos y 2.858.859.526 bytes** → el 65 % de los archivos son
  duplicados exactos (ruedas `.whl` repetidas en 9 carpetas, snapshots de publicación,
  árboles `pytest-tmp`).
- Documentos redactados (`.md .txt .docx .pdf .html`): 3.068 rutas → **825 contenidos únicos**.
  Mi mitad: 1.534 rutas → 774 contenidos únicos, 56 MB.

Carpetas más pesadas, todas copias del mismo repositorio de trabajo:
`2026-12-02/qui/work/publication-handoff-final-20261203` (2,5 GB),
`.../olfucktory-validation` (1,3 GB), `.../publication-tests` (579 MB),
`.../leonardo_integral` (431 MB).

## 2. Informes finales leídos enteros

| Archivo | Qué cierra |
|---|---|
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-02/qui/outputs/OLFUCKTORY_Auditoria_global_2026-12-02.html` | Auditoría global en 6 bloques (diagnóstico, ciencia, ingeniería, GitHub, Mac/Leonardo, producto) |
| `.../qui/outputs/OLFUCKTORY_Reparacion_2026-12-02.html` | Reparación verificada: EC50/dosis, recorrido, runtime, wheel, GitHub, datos |
| `.../qui/outputs/OLFUCKTORY_Validacion_computacional_2026-12-03.html` | Campaña del 3-dic: seis casos Mac/Leonardo, H7 pendiente, veredicto por capacidad |
| `.../qui/work/computational_foundation_hnb08.md` | H18/HNB08 recalculado + Foundation v2 (MITRA/TabICL/TabDPT) |
| `.../qui/work/evaluacion_cientifica_20261202/INFORME_V3.md` | Siete fases recalculadas (HNB09, 10, 14, 16, 20, 21, 22) |
| `.../qui/work/leonardo_audit.md`, `.../qui/work/publication_repair.md` | Operación Mac/Leonardo; exportación saneada y CI |
| `.../qui/work/olfucktory-validation/olfucktory/VALIDACION_COMPUTACIONAL_20261202.md` | Documento de campaña dentro del propio repositorio |
| `.../qui/work/olfucktory-validation/docs/PUBLICACION_VERIFICADA.md` | Procedimiento de publicación saneada |
| `.../qui/work/publication-handoff-final-20261203/exportacion/docs/handoffs/2026-11-03/HANDOFF_PAUSA_2026-11-03.md` y `AUDITORIA_FINAL_50_MISIONES_2026-11-03.md` | Traspaso del 3-nov y cierre de las 50 misiones |
| `.../qui/work/leonardo_integral/codigo_release_final/olfucktory/VEREDICTOS.md` y `.../ESTADO.md` | Veredictos VIVO/MUERTO/SIN JUZGAR y estado de biblioteca y modelos |
| `.../codigo_release_final/olfucktory/maestro/MASTER_EXECUTION_STATUS.md`, `CONTRATO_EVIDENCIA_20261202.md`, `RELEVO_CLAUDE_20261201.md`, `AUDITORIA_INTEGRACION_HNB01_22_20261202.md` | Estado maestro, contrato de evidencia, relevo e integración HNB |
| `/Users/xavimartinezcontero/Documents/Codex/2026-12-01/referenced-chatgpt-conversation-this-is-an/work/render_text.txt` | Texto completo (32 páginas) del Plan Maestro v1.0 |

## 3. Cifras, con su etiqueta

«Demostrado» = recalculado aquí o reproducido con control; «medido» = número producido por una
ejecución registrada; «solo comunicado» = lo afirma un informe y no se ha reproducido.

### 3.1 Ciencia (OLFUCKTORY)

| Cifra | Etiqueta | Fuente |
|---|---|---|
| HNB08 AUROC macro: H18-R directa **0,769315**; híbrido con bulbo **0,767930**; permutado 0,769298; recalibrador solo H18 0,769152; control peso/logP 0,620772; lectura bulbo 0,642227 | demostrado (recalculado desde predicciones selladas; **comprobado por mí**: el `.npz` tiene 4.230 × 55, `grupos` 547, 5 pliegues, 2.000 réplicas, semilla 20261202, y los AUROC del JSON coinciden al sexto decimal) | `.../qui/work/validation-computational/hnb08-outer-fijo/RESULTADOS.json` y `outer_fijo_oof.npz` |
| Añadir el bulbo **no mejora**: Δ −0,001385, IC95 [−0,002745; −0,000340] | demostrado | mismo archivo |
| Foundation v2: campeón 0,931909; **TabICL 0,945468** (Δ +0,013560 [0,008174; 0,019745], exploratorio); TabDPT 0,931160 (Δ −0,000749, inconcluso); MITRA 0,917721 (Δ −0,014188, no aprobado); control físico 0,900854 | medido en Leonardo; TabICL queda exploratorio porque v1 ya se había visto | `.../qui/work/computational_foundation_hnb08.md` |
| Foundation: 6.672 moléculas × 626 variables, 6.222 positivas, 450 negativas, 4.030 conglomerados, 5 pliegues sin conglomerado compartido, 117 NaN imputados con mediana | medido | mismo |
| HNB09 mezclas: 196 pares admisibles; Δ Pearson frente al mejor control: Bushdid −0,1569 [−0,3671; 0,0730], Ravia +0,0201, Snitz −0,0491; potencias 0,14–0,19 | demostrado (predicciones reconstruidas con error ≤3,4e−16) | `.../evaluacion_cientifica_20261202/INFORME_V3.md` |
| HNB10: AUROC de anotación de catálogo 0,8412 (molécula) y 0,7918 (andamio); correlación por persona 0,0594–0,0962 | medido; «aprobado» significa ganar a un nulo permutado, no a un baseline competitivo | INFORME_V3.md |
| HNB14 habituación: 56 personas, reducción de MAE 0,5116 [0,2742; 0,7547]; equilibrio: 21 odorantes, 102 condiciones, reducción MAE log10 0,7624 [0,6933; 0,8323] | demostrado (reconstrucción con error 0) | INFORME_V3.md |
| HNB16: Keller 27.701 valoraciones por pregunta; cobertura nominal 80 % → agrado 73,98 %, intensidad 78,89 %; potencia previa máxima 0,425 | demostrado / inconcluso | INFORME_V3.md |
| HNB22: agrado k20 CRPS 15,0846 frente a población 15,7712 (−4,35 %); **control personal sencillo 14,7900** (el modelo pierde: +1,99 %, IC [−1,61 %; +5,75 %]) | demostrado | INFORME_V3.md |
| HNB18 rho parcial 0,0948 [−0,1581; 0,3757]; HNB19 44 sujetos, R² 0,1244, p espacial 0,2662; HNB20 rho −0,176/+0,127, p≈0,728; HNB21 EEG con un solo olor admisible | medido, todos inconclusos o exploratorios | INFORME_V3.md y validación del 3-dic |
| EC50 CLEAN vigente: 126 filas / 56 moléculas antes de filtrar; **124 filas, 54 moléculas, 42 receptores** tras exigir EC50 puntual; mediana 2 receptores por molécula; 252 de 1.431 pares (17,6 %) comparten receptor | medido | auditoría global, bloque 02 |
| MolOR precalculado: 6.329 × 378 logits, 201 genes/proteínas, 151 moléculas fuera de dominio en CSV aparte (intersección cero) | medido | auditoría global, bloque 02 |
| Integridad: **148/148 SHA256 correctos** en 20 carpetas HNB | medido; acredita integridad, no veracidad | auditoría global |
| Biblioteca: `library.duckdb` 570.082 moléculas / 1.678.749 `observation`; ampliada `library_final8d_post_mac.duckdb` **621.114 moléculas**, 580 fuentes, 2.943.602 `observation`, 1.550.138 `prediction`, 34.247 moléculas con percepción | medido con DuckDB en solo lectura | auditoría global, bloque 02 |
| Techo humano: dos paneles independientes coinciden 0,748 AUC; el mapa llega a 0,625 = **47 % de la señal alcanzable** | solo comunicado (VEREDICTOS.md, 2-nov) | `.../codigo_release_final/olfucktory/VEREDICTOS.md` |
| Capa del receptor: cinco intentos, cinco negativos (pilots 0,416 vs híbrido 0,359; nose pan-receptor 0,7436 frente a 0,7728 del control; nose_v2 −0,0126; bolsillo 0,7557 frente a 0,7858; LORAX R² 0,060) | solo comunicado (medido en noviembre, no reproducido aquí) | VEREDICTOS.md |
| OLF-FORGE (buscador): ventaja mediana +0,516 sobre el azar en 5 de 7 ejes | solo comunicado | VEREDICTOS.md |
| EC50/potencia: 1.298 pares, 306 moléculas, 513 receptores; molécula+receptor r = 0,332, error 0,879 órdenes frente a 0,955 de solo molécula; aporte del receptor +0,076 [0,035; 0,116] | solo comunicado (ESTADO.md, 4-nov) | `.../codigo_release_final/olfucktory/ESTADO.md` |
| Volatilidad medida sube el detector «¿huele?» de 0,925 a 0,940 (+0,0155 [0,008; 0,024]) — primer positivo del proyecto | solo comunicado | ESTADO.md |

### 3.2 Ingeniería, publicación y operación

| Cifra | Etiqueta | Fuente |
|---|---|---|
| Wheel defectuoso (ENG-01): 9.280.129 bytes, SHA `fe36f29d…c9a00f1`, **1.253 `.py` y ningún JSON/HTML/bundle** | **demostrado por mí**: recalculé el SHA y abrí el zip; 1.258 entradas = 1.253 `.py` + 2 `.txt` + 3 de metadatos | `.../qui/work/wheels/olfucktory-0.1.0-py3-none-any.whl` |
| Wheel reparado del 3-dic: SHA `c95c970735d883de5aa4573ab197bcaac71c5c2db351f39d727d9ddff0207939`, **1.261 `.py` idénticos a fuente + 355 `.md` + 95 `.json` + 4 `.html`** | **demostrado por mí** (mismo método); confirma que el defecto de recursos quedó cerrado | `.../qui/work/leonardo_integral/release_metadata_20261203/olfucktory-0.1.0-py3-none-any.whl` |
| Antes: Mac 126 pasadas / 2 omitidas con los mismos cinco archivos de CI, GitHub 120 pasadas / **6 fallos**; 22 ejecuciones CI rojas consecutivas desde el 30-nov | medido | auditoría global, bloque 04 |
| Después: gate Mac **1.330 pasadas / 19 omitidas**; CI GitHub **1.331 / 18 / 0 fallos**, run 46927776629 | medido (recibos y log incluidos) | `.../qui/work/github_repair_ci.json` y `.log` |
| Campaña del 3-dic: **11.849 pruebas superadas, 252 omitidas, 0 fallos**, 12.101 nodeids únicos (unión sin duplicados, excluye `tests/` PostgreSQL) | medido | validación computacional 3-dic |
| Seis casos Mac vs Leonardo: **23.346 valores comparados, 0 discrepancias** (atol 1e−6, rtol 1e−5), 58 activos verificados por SHA | medido | mismo |
| H7: 10 moléculas × 378 canales, 201 genes, 3.780 predicciones receptoriales; de 30 objetivos → **18 valores y 12 abstenciones**; 443 activos verificados | medido en Mac; **pendiente en Leonardo** | mismo |
| Datos autorizados para copiar a Leonardo: **385 archivos, 2.189.774.929 bytes (2,19 GB)**; bloqueado por el certificado SSH de CINECA caducado | medido | mismo |
| Exportación saneada 03: 1.329 correctas, 19 omisiones, 0 fallos; 8.017 artefactos (7.127 textos saneados, 890 binarios idénticos «no reauditorados»), 41 exclusiones; manifiesto SHA `7f61b01f…` | medido | `.../qui/work/publication_repair.md` |
| Mac: 304.963 archivos del checkout, 103.958.223.087 bytes; `var/` 73,20 GiB; **~10 GiB libres (98 %)** | medido | `.../qui/work/leonardo_audit.md` |
| Leonardo: HOME 48,24/50 G (1,8 G libres), WORK 947,4 G/1 T, SCRATCH large 787,4 G; **26.989 horas de saldo local restantes** (no horas GPU) hasta 26-ene-2027; 27 entradas Slurm: 17 COMPLETED, 7 CANCELLED, 3 FAILED | medido | mismo |
| `library.duckdb` (438.841.344 bytes) tiene copia idéntica en Leonardo, SHA `07bc6d87…bc80` en ambas | medido | mismo |
| Git: Mac 8.035 archivos versionados / GitHub 7.997; 1.227 commits; 279 ramas locales, 10 remotas, 20 worktrees, 5 tags locales, 0 releases, `main` sin protección; **4.377 archivos bajo `var/` publicados** (828 parquet, 9 joblib, 1 duckdb, 2 sqlite) pese a que el README dice «solo código e informes» | medido con `git ls-tree` | auditoría global, bloque 04 |
| Matriz maestra: **523 filas** (496 + 27 de la oleada 3) y **0 capacidades completadas** en el sentido de la directiva | medido sobre el CSV | `.../codigo_release_final/olfucktory/maestro/MASTER_EXECUTION_STATUS.md` |
| Suite real: 8.032 tests en 636 ficheros (7.774 pasan, 25 fallan, 233 se saltan) + 167 de `tests/` que mueren por PostgreSQL | medido el 28-nov | mismo |
| HNB-01..22: 551 tests verdes, **validadas 0**; `machine.py` no importa ningún `hnb*`; `recorrido` declara `esta_en_la_cadena_de_la_maquina: False` | demostrado a mano el 2-dic | `.../maestro/AUDITORIA_INTEGRACION_HNB01_22_20261202.md` |
| Demostradores del 30-nov: 8 de 11 recorridos completos, 2 parciales, 1 no ejecutable; **0 de 11 con validación experimental y 0 de 11 con preparación industrial** | solo comunicado (acta histórica) | auditoría global, bloque 06 |

### 3.3 Prueba funcional con datos reales (lo que de verdad corre)

`/Users/xavimartinezcontero/Documents/Codex/2026-12-02/qui/work/integracion_real/` guarda la salida
real de seis casos. El caso `mezcla_ec50.json` muestra el comportamiento exacto: dosis 100 µM
declarada **en el receptor** (`inferida_por_transporte: false`), EC50 desde
`var/olfucktory/receptorial/ec50_clean_d02_20261128.parquet` con SHA `5454c03f…`, cobertura 2 de 2
en `concentracion_sobre_ec50` y **abstención** en presión de vapor y en
`conc_referencia_mg_m3` («el umbral hay que panelearlo; no se toma de ninguna tabla»). En el caso
monomolecular, seis de nueve etapas se abstienen con motivo escrito. Es la mejor evidencia de que
el sistema prefiere callar antes que inventar.

## 4. El Plan Maestro del 1 de diciembre (lo más útil para la IAG)

`/Users/xavimartinezcontero/Documents/Codex/2026-12-01/referenced-chatgpt-conversation-this-is-an/outputs/OLFUCKTORY_Master_Implementation_Plan.docx`
(32 páginas; texto plano en `work/render_text.txt`; PDF idéntico en `work/render_final/`).

Estructura: 12 steps científicos + step 13 de interfaz privada, en cuatro fases.
Step 01 auditoría de arquitectura (entregable `AI_ARCHITECTURE_MASTER_REGISTRY`), 02 grafo de
conocimiento neurosimbólico, 03 cinco foundation models (molecular, receptor, espectroscópico,
neural, perceptual), 04 multimodal, 05 mixture of experts, 06 física e incertidumbre, 07 biología,
08 causalidad, 09 generativo, 10 aprendizaje activo, 11 razonamiento, 12 aprendizaje continuo,
13 interfaz privada con memoria compartida (componentes 13A–13I).

Lo que lo hace valioso como material para una IA general, y no solo como plan de olfato:

- Escala de evidencia explícita en cinco estados (existente y verificado / existente por auditar /
  propuesto / experimental / validado y aprobado), con la regla de que **nombrar un modelo no
  certifica que esté entrenado, conectado ni validado**.
- Separación operativa entre «registrar una conversación», «extraer memoria», «recuperar contexto»,
  «entrenar modelos propios» y «ajustar un modelo externo», con una columna de *qué no demuestra*
  cada operación. Dice literalmente que instalar un conector MCP no permite leer todos los chats y
  que recuperar contexto no cambia los pesos del proveedor.
- Condición de culminación: trazabilidad de extremo a extremo, permisos por rol y ciclos de mejora
  reproducibles; «una conversación fluida con el copiloto, por sí sola, no acredita esta condición».
- Restricciones heredadas que el plan respeta: no reabrir EC50, no abrir Kehl/E1–E9, MCE-06
  bloqueado.

## 5. Contraste con los archivos ya existentes del equipo

Busqué en `AUDITORIA_WEIGHTLAB.md` y `MATRIZ_INTERACCIONES.csv` del espacio compartido
(`…/scratch-2026-12-22-bc9e4d/`): **cero coincidencias** para «olfucktory», «HNB08», «MolOR»,
«olfat*» o «perfum*». Esos dos archivos tratan WeightLab/Interacciones (cuantización 4 bits en
Qwen2.5-7B, etc.). Por tanto **todo lo de este informe es NUEVO** respecto a ellos; no hay nada que
marcar como YA ESTÁ ni como CONTRADICE.

## 6. Lo desfavorable (no suavizado)

1. **Ninguna capacidad validada.** 523 filas de matriz, 0 completadas; HNB-01..22 con 0 validadas;
   demostradores 0 de 11 con validación experimental. Integrar no es validar.
2. **El bulbo no aporta.** Añadirlo empeora el AUROC (Δ −0,001385) y el recalibrador sin bulbo
   iguala o mejora las pérdidas. La capa receptorial acumula cinco negativos medidos.
3. **La personalización pierde contra un control trivial**: HNB22 mejora frente a población pero no
   supera la distribución de valoraciones de la propia persona (14,79 vs 15,08 CRPS).
4. **Mezclas sigue sin potencia**: 196 pares, potencias 0,14–0,19; en Bushdid el control de
   solapamiento (0,643) gana al motor (0,486).
5. **Etiquetas peligrosas en el inventario**: MOXMIX (array de sensores MOX) figuraba como
   humano/psicofísica/persona y pasaba el contrato de admisión humana. Corregido el 2-dic, pero el
   riesgo era real y venía documentado desde HNB09.
6. **Semántica GOLD/SILVER/BRONZE contradictoria**: el contrato promete «observation siempre GOLD» y
   la base ampliada tiene 2.398.496 GOLD, 376.685 SILVER y 168.421 BRONZE dentro de `observation`.
   Varios consumidores no filtran `evidence_tier`.
7. **Derechos sin cerrar**: 1.332.385 observaciones `internal_research_only` y 285.569
   `owner_asserted_unverified`; conflicto de licencia en M2OR v1.2 (web «All Rights Reserved» vs
   GitHub Apache 2.0); contradicción `nose.py` / `provenance.py` con Leffingwell/Arctander/Dravnieks,
   **en pausa por decisión del titular**; 4.377 archivos bajo `var/` publicados en un repositorio
   cuyo README dice que no publica datos. DREAM 2025 está excluido de la evidencia vigente por
   prohibición expresa y sus datos brutos siguen en disco bajo
   `.../olfucktory-validation/var/olfucktory/downloads/dream2025_satarifard/`.
8. **Un resultado se retiró**: el benchmark de noviembre deja de ser evidencia vigente porque faltan
   pesos y 1.458 de sus 4.762 filas pertenecen a la reserva L1.
9. **La suite puede mentir**: con `OMP_NUM_THREADS=2`, un proceso que importó `lightgbm` muere con
   SIGSEGV en el forward del GNN de H18 y «96 tests desaparecieron sin un solo rojo» (rc 139).
10. **Disco crítico**: ~10 GiB libres en el Mac (98 %), HOME de Leonardo al 97 %. Y 65 % de archivos
    duplicados dentro de esta misma zona de Codex.
11. **El 3-dic no produjo nada**: la carpeta «como-harias-el-llm-x20-olfucktory» solo tiene caché
    Swift y un log vacío.
12. **MCE-06 está bloqueado por revisión de seguridad** desde el 28-nov; el estado maestro pide
    expresamente no retomarlo ni reformularlo por otra vía.
13. **Documentación desfasada**: cabeceras que dicen que EC50 es «SIEMPRE None» cuando ya está
    conectado; README que describe GENESIS y el puerto 8000 cuando la plataforma vive en 8101.

## 7. Pendientes que deja esta zona

1. Renovar el certificado SSH de CINECA (2FA del titular) → copiar los 385 archivos (2,19 GB),
   ejecutar los seis casos y H7 en Leonardo con el paquete nuevo y comparar con la política fijada.
2. Repetir los seis casos con el paquete de etiquetas corregidas: los resultados mostrados
   pertenecen al paquete anterior (`3994132a`), no al vigente (`c95c9707`).
3. Reejecutar Foundation con el payload corregido: la copia que hay en Leonardo sigue siendo la del
   payload defectuoso (cuatro columnas de volatilidad NaN).
4. Inventariar y clasificar los 4.377 archivos de `var/` publicados y alinear el README.
5. Cerrar los cuatro tests rojos (B-13 a B-16) y las seis tareas baratas de identidad (B-04, B-06,
   B-09, B-10, B-07, B-08/B-11), incluida `clave_valida`, que hoy acepta una InChIKey con basura
   después de los 14 primeros caracteres.
6. Desglosar los 18 tracks del Grand Challenge que están en DESCONOCIDO leyendo informes ya en
   disco (sin cómputo): es lo que más valor aporta según el propio estado maestro.
7. Decidir `var/pgdata` (~93 MB, posible base PostgreSQL real sin respaldo confirmado) y levantar
   PostgreSQL en `localhost:54329` o marcar los 167 tests como dependientes de servicio.
8. Un ciclo prospectivo de verdad: predicción congelada → medida nueva → comparación. Todo lo
   recalculado en diciembre es retrospectivo sobre material ya visto.

## 8. Qué no he leído

- Los 10.047 `.py`, 9.854 `.json`, 2.055 `.parquet`, 485 `.csv`, 276 `.duckdb`, 198 `.npz`, 163
  `.pt` y 215 `.sbatch` de la zona: de ellos solo miré propósito y resúmenes de resultados
  (`RESULTADOS.json`, `RESUMEN.json`, recibos, manifiestos).
- `MASTER_TODO_COMPLETO.md` (760 KB), `TAREAS.md` (970 KB), `MICROTAREAS.md` (3,5 MB),
  `MICROTAREAS.html` y `PARALELISMO.html` (15,5 MB cada uno): leídos solo por encabezado; son
  listas de microtareas de grano más fino que una capacidad.
- Los 1.534 documentos de la mitad 1 (los lee el otro agente) y los 51 contenidos únicos que solo
  aparecen en esa mitad.
- Las 32 páginas PNG renderizadas del plan (son imagen del mismo texto que sí leí).
- Material descargado de terceros, que **está pero no se resume**: DREAM 2025 (Satarifard),
  `dream_mixtures_alternativas`, materiales suplementarios de OSF (`Supplementary_Materials.docx`,
  `Study1/Study2-analysis.txt`, `R_script.txt`), volcados de Rhea/ENZYME y las licencias de
  paquetes (`foundation/licenses/`).
- No encontré ningún `auth.json`, `.env`, credencial ni clave en la zona; tampoco los busqué dentro
  de los ZIP.
