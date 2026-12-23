# HUECOS_CODEX — qué falta en la lectura de `/Users/xavimartinezcontero/Documents/Codex`

Agente: huecos. Fecha: 23-dic-2026. Método: `find -maxdepth 2` sobre el árbol real, comparado con las
carpetas declaradas por las 20 zonas; después lectura directa de los documentos importantes que nadie
había abierto, y comprobación de 14 cifras contra los archivos originales.

Todo en solo lectura. No se abrió ningún `.env`, `auth.json`, clave ni credencial. Sin red.
Etiquetas: **demostrado** = lo he abierto y recalculado yo; **medido** = lo recalculó un lector;
**comunicado** = lo dice un documento y nadie lo ha contrastado.

---

## 1. Carpetas sin cubrir

El árbol real tiene **53 carpetas de día**, **7 carpetas raíz de proyecto** y **126 subcarpetas de
primer nivel**. Las zonas declaradas cubren todas menos **20 subcarpetas**. De esas 20:

| Subcarpeta no declarada | Contenido real |
|---|---|
| `2026-08-03/chunk-6-verification-seals-and-5c` | **vacía** (0 archivos) |
| `2026-08-11/ya` | **vacía** |
| `2026-08-12/he-cerrado-todo-lo-ejecutable-cambra` | **vacía** |
| `2026-09-06/est` | solo un `.DS_Store` (8 KB) |
| `2026-09-07/cambra-mobile-qa` | **vacía** |
| `2026-09-10/nos` | **vacía** |
| `2026-09-13/referenced-chatgpt-conversation-this-is-an` | **vacía** |
| `2026-09-14/ser-f-cil-conseguir-clientes` | **vacía** |
| `2026-09-15/para-lo-de-cambra-checkin-veo` | **vacía** |
| `2026-09-27/construccion-app-site-cambra-metete-en` y `-2` | **vacías** |
| `2026-10-18/referenced-chatgpt-conversation-this-is-an-2` | **vacía** |
| `2026-10-19/investiga-si-podemos-dise-ar-desde`, `new-chat`, `new-chat-2`, `proyecto-ai-ventures-5-mvp-development` | **vacías** |
| `2026-11-10/new-chat` y `new-chat-2` | **vacías** |
| `2026-12-14/referenced-chatgpt-conversation-this-is-an-2` | **vacía** |
| **`2026-12-22/quiero-que-ejecutes-la-campa-a`** | **7,0 GB, 5.195 archivos. El hueco de verdad** (§2) |

También existe `2026-10-20` (carpeta de día **vacía**): el informe `codex_oct_c` dice que «no existe».
Matiz menor: existe pero no contiene nada. Y `2026-10-30` / `2026-10-31` efectivamente **no existen**,
como declaró `codex_oct29_resto`.

**Conclusión:** salvo el 22-dic, la cobertura de carpetas es completa. 19 de las 20 ausencias son
carpetas vacías (conversaciones sin archivos adjuntos). Lo que falta no son carpetas: son **documentos
dentro de carpetas ya asignadas** (§3).

Fuera del árbol de carpetas siguen sin cubrir, por agentes que se detuvieron antes de escribir:
- **`agentes/codex_nov_c2/`** está vacío: la mitad par de `2026-11-07` nunca se leyó. **Cubierta hoy
  en parte** (§2.2).
- **`agentes/codex_subagentes/` no existe**: los registros de `~/.codex/sessions` y
  `archived_sessions` siguen sin leer por nadie. No están bajo `Documents/Codex`, así que no
  aparecen en el diff de carpetas, pero el hueco es real.

---

## 2. Documentos importantes que nadie había leído, y que he leído yo

### 2.1 La campaña del 22 de diciembre: WeightLab e Interacciones **sí están en Codex**

`/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a`
(7,0 GB, 5.195 archivos; `outputs/` 4,8 GB y `work/` 2,2 GB).

Esto **invalida el titular del §1 de `ESTADO_resto.md`**, que afirma que en Codex no hay nada de
WeightLab ni de Interacciones. Contiene [demostrado, abierto hoy]:

- `work/history_sources/`: **32 carpetas** WeightLab (WL2–WL21, Órbitas 8–12, WL22 Unified,
  `WeightLab_CPU_4bit`, `WeightLab_Cancelacion`, `WeightLab_MatVec`,
  `WeightLab_Investigacion_2026-12-20`) y `work/received/` con `Interacciones_LXVIII/LXIX/LXX`.
- `outputs/Reports/INFORME_ESTADO.md`, `status.json` (esquema 2, 22-dic 02:16),
  `AUDITORIA_HISTORICA.md`, `outputs/WeightLab_22_UNIFIED/AUDIT.md`,
  `outputs/Interacciones_LXX/AUDITORIA.md`, `outputs/Benchmarks/Mac_Qwen/`.

Cifras nuevas que ningún ESTADO recoge [demostrado]:

| Dato | Valor |
|---|---|
| Trabajos Slurm enviados por la campaña | **0**; 0 GPU, 0 CPU, 0 nodos, 0 GPU-horas |
| Saldo de Leonardo | **desconocido**: no se pudo ejecutar `saldo` |
| ZIP históricos auditados | **32 ZIP**, 1.326.392.806 bytes comprimidos, **2.993 entradas**, CRC completo correcto |
| Recuperación de la biblioteca | **46 de 68** entradas (35 ZIP + 11 documentos); **22 ZIP grandes pendientes** (pesos WL7–WL12 y Órbitas) |
| Cota de GPU-horas pedida | Interacciones **197,5** + WeightLab **3.343,5** = **3.541 GPU-horas** (máximos de plan, no cuota concedida) |
| Inferencia CPU real de Pythia-70M | safe 114,854214 PPL · negative **2,493972 bits y 121,978975 PPL (+6,2033 %)**; **no cumple** el objetivo del 2 % frente al mejor control local |
| MPS | safe 114,855846 · negative 121,979440 (+6,2022 %); paridad estricta por token **no superada** (NLL máx. 0,011030 > 0,005) |
| WL19 recalculado | `paths` 82,5979 PPL vs **71,7536** de TC4 = **+15,1133 %**: no cumple |
| WL21 en CPU | reducción de MSE **6,2271 % a 3 bits** y **5,4389 % a 4 bits** (entradas sintéticas, no PPL de Qwen) |
| Interacciones | **3.205 preguntas únicas** (2.000 wiki + 1.205 hot); brazo B usa **60,2150 %** menos tokens conservando las frases de apoyo en 3.154/3.205 |
| WL1 | **no existe ningún ZIP llamado WeightLab_1**; el cuaderno del 20-dic es precursor por mecanismos, no por identidad |

Avisos propios del paquete que conviene conservar: hay **dos ramas distintas llamadas WL7**; WL13–15
conservan un `LEEME.md` que todavía describe WL12; y la cuantización de ambos paquetes **reconstruye a
BF16 para evaluar**, así que no hay kernel GPU comprimido que demuestre ahorro de VRAM ni de energía.

**AQUA, TRACE y Quantum Lab siguen sin aparecer**: los 61 aciertos de grep en esta carpeta son
vocabularios de tokenizador (`ĠAqua`, `Ġtraced`, `ĠQuantum`), `libsystem_trace.dylib` y un prompt de
ejemplo. El §1 de `ESTADO_resto` acierta en esos tres nombres.

### 2.2 La mitad par del 7 de noviembre (zona `nov_c2`, que no leyó nada)

Leídos hoy enteros `work/local/hallazgos_locales.txt`, `work/github/hallazgos_github.txt`,
`work/local/oficial_notas_adenda.txt`, `outputs/auditoria_olfucktory/INFORME.md`,
`resumen_solapamiento.csv` y `source_audit.json`. Hallazgos que no están en ningún ESTADO
[demostrado por lectura directa]:

1. **El trabajo vive solo en este Mac.** `genesis-discovery` main local
   `65904dac…` va **121 commits por delante** de `origin/main`; el CSV de 6.480, el
   `paquete_H18_externo.zip` y `etiq_fuentes_ampliado.npz` están **sin commit** y no aparecen en
   ninguna de las 12 ramas remotas. **En las 12 ramas no hay ningún `.pth`, `.pt` ni `.ckpt`.**
   Si este disco se pierde, GitHub no lo reconstruye.
2. **Los pesos oficiales de MolOR ya están en local**: 11 archivos en `data/warehouse/molor` con MD5 y
   tamaño coincidentes con Zenodo 13765978. Eso **desmiente la versión de «pesos en cola»**; el trabajo
   remoto 63777241 sigue sin verificar.
3. **Semántica de etiquetas, con números**: primario 3.186×55 = **8.752 unos y 166.478 ceros**;
   ampliado 6.480×55 = **30.052 unos y 326.348 ceros**; sin NaN ni máscara. El cero es «descriptor no
   usado», no negativo humano. **Sí existen negativos explícitos, pero solo en las máscaras
   auxiliares**: `aux_S7.npz` RM 6.480×47 tiene 4.265 celdas observadas (**1.017 positivos y 3.248
   negativos explícitos**) y 300.295 enmascaradas; PM 6.480×3 tiene 3.733 observadas. La cabeza
   principal H18 entrena con BCE **sin** esa máscara. Matiza (no contradice) el «0 descriptores
   entrenables en binario» del §5 de `ESTADO_olfucktory`: los negativos que hay son de **receptor**,
   no de descriptor.
4. **Solapamiento MolOR ↔ H18, medido**: de las 6.480 moléculas, **380 coinciden por InChIKey
   completo, 59 más solo por conectividad y 6.041 están ausentes** del corpus indexado (en las 3.186:
   312 + 53 + 2.821). La pertenencia al entrenamiento de cada checkpoint sigue **desconocida**.
5. **Linaje OOF verificado**: los 16 OOF se reconstruyen exactamente desde 80 `cv_*.npz`; ningún grupo
   cruza pliegues; s1/s2 son semillas de modelo con partición fija s0 — la advertencia del LEEME queda
   resuelta. Aviso: `partes_mac` contiene 40 partes que usan los mismos índices y producen **valores
   distintos**; no mezclarlas.
6. **Adenda MolOR oficial** (cinco NPZ sin commit): scaffold AUROC **0,9452** / AP 0,6909 frente al
   reentrenado local **0,6396** / 0,1708 sobre los mismos pares. Pero los NPZ **no llevan SHA del
   checkpoint, ni commit, ni comando, ni manifiesto de entrenamiento**: la identidad entre los pesos
   oficiales autenticados y esas predicciones **no está demostrada**, y los IC del adjunto se
   conservan «como reportados, no reproducidos». OR1M tiene 5 positivos.

### 2.3 Otros originales abiertos hoy

- `work/repair20/consumer-base/AGENTS.md` (CAMBRA, 61 KB, declarado sin leer en `oct_b2`): es un
  registro por bloques en orden inverso. Confirma el bloque 57 (1375/1375, «Copy preview only») y
  aporta un dato que no está en `ESTADO_cambra`: el **bloque 56 propuso un plan de socios de
  29/49/99 € sin IVA, no aprobado y con las compras desactivadas**. Suma un octavo modelo de precio.
- `LMStudio-Workspace/memoria/entradas/*` (dos archivos) — ver §4, cifra errónea.

---

## 3. Lo que sigue sin leer (y por qué importa)

| Qué | Dónde | Por qué importa |
|---|---|---|
| Registros de subagentes y sesiones | `~/.codex/sessions`, `~/.codex/archived_sessions` | **Nadie los ha leído**: el agente de esa zona no dejó informe. 515 subagentes y 931 revisiones sin archivo |
| `KNOWN_DEBT.md` (92.398 bytes, dos copias idénticas) | `2026-08-11/vam/outputs/CAMBRA-v0.97.0/src/docs/` y `.../cambra-global-p1-p5/src/docs/` | Es la deuda declarada de CAMBRA Pagos. No la he leído: el producto está abandonado desde el 13-sep y la decisión de archivarlo no depende de su detalle |
| `Decision_Log.md` (~270 KB) y los 82 registros de decisiones de CAMBRA | zonas `ago_a`/`ago_b` | Siguen por volumen; las decisiones vigentes del Club sí están verificadas |
| Las otras 21 `AUDITORIA.md`/`AUDIT.md` del 22-dic y los 22 ZIP pendientes | `2026-12-22/.../outputs`, `work/received` | Leí los tres informes maestros; el resto por volumen y por el límite de disco |
| Cuerpo de `spec_v1.4.0` (13 documentos normativos) | varias zonas | Es especificación, no resultado. Confirmado el recuento de 234 requisitos |
| Código fuente (≈10.000 `.py`), imágenes, PDF renderizados, ZIP | todas las zonas | Regla de disco y de volumen; ningún ZIP se descomprimió |
| Material descargado de terceros | todas las zonas | Declarado por los lectores; no es obra propia |

---

## 4. Cifras comprobadas contra el original

He reabierto los archivos citados y recalculado. **14 cifras: 12 correctas, 1 errónea, 1 mal citada.**

| # | Cifra del ESTADO | Archivo original | Resultado |
|---|---|---|---|
| 1 | CAMBRA: 4.915 pruebas en 354 archivos (8-sep) | `2026-08-23/…/work/cambra-final-fix/.release-evidence/{vitest-raw,tests}.json` | **Correcta.** `testFiles: 354`, `passed: 4915`, `failed: 0`, 1.208 suites, 2026-09-08T12:23Z |
| 2 | CAMBRA: bloque 57, 1.375 pruebas y 0 fallos | `2026-10-04/…/work/audit57/final-verification.json` | **Correcta.** `pass: 1375, fail: 0`. Matiz: `scope: "Copy preview only"`, `published: false`, fecha 2026-10-07 |
| 3 | Club: 79 €/mes y los otros precios «nunca aprobados» | `…/repair18/brain/collaboration/decisions/club-seo-2026-10-16.json` | **Correcta** literalmente: 79 EUR/mes, Stripe, `closed_waitlist_only`, `replacesCodePrices` 69/690/100 |
| 4 | «326.108 € de ahorro» del cierre de julio | `2026-08-03/cambra-project-handoff-notes/outputs/CIERRE_CAMBRA_09jul2026.md` l.23 | **Correcta** como cita: `total_savings €326.108` (y sigue sin ser real) |
| 5 | BRAIN: 578 ciclos = 574 + 2 + 1 + 1 | `…/repair27/restored-brain-2026-10-27/BrainPipelineRun.json` | **Correcta, recontada**: 578 = 574 `done` + 2 `failed` + 1 `skipped_busy` + 1 `running` |
| 6 | BRAIN: 81 ediciones publicadas | misma carpeta, `BrainPublishedEdition.json` | **Correcta**: 81 (y `BrainEditorialAiReview` = 114, `BrainMagazineDraft` = 242) |
| 7 | Leonardo: 40.000 / 13.011 / 26.989 hasta el 26-ene-2027 | `2026-12-02/qui/work/leonardo_audit.md` l.18-20 | **Correcta**, con el aviso del propio archivo: son unidades de `saldo`, **no horas GPU** |
| 8 | Piloto 200: 0,795843 → 0,732497, Δ −0,063346 [−0,07592; −0,04355] | `2026-11-07/…/outputs/piloto200/resultados.json` | **Correcta en los siete brazos**: aleatorio 0,752195 · MolOR barajado 0,752075 · MolOR solo 0,507219; las 10 puertas en `false` |
| 9 | HNB08: −0,001385 / −0,001368 / −0,001222 y 97,8 % fuera de [0,1] | `2026-12-02/qui/work/validation-computational/hnb08-outer-fijo/RESULTADOS.json` | **Correcta**: −0,001384904 · −0,001367910 · −0,001221820; `fraccion_score_fuera_0_1 = 0,97825`; Brier −0,05538 y logloss −0,14349 frente a la directa, y 6,4e-05 / 6,2e-04 frente al permutado |
| 10 | Cobertura: 34.460 moléculas (5,8 %), 2.237 medidas, 15 receptores, 42 descriptores | `2026-11-06/…/spec_v1.4.0/tasks/evidence/MAPA_COBERTURA_20261105.md` | **Correcta**: 34.460 = **5,82 %**, 2.237 medido, 15 receptores con ≥40/≥40, 42 descriptores con ≥30 positivos de ≥2 fuentes |
| 11 | SIK3: 11.696 sitios, 2.207 con p<0,05, 782, 80 con q(BH), 38 con q+FC, 4 con Welch | `2026-10-19/…-2/work/reproduction_check/SIK3_reproducible/phosphoproteomics/results/{summary.json, sites_reanalysis.csv}` | **Correcta y recontada**: 11.696 filas, **2.207** con `pvalue (t-test)` < 0,05, 782 / 38 / 80 / 4 / 10, 4.040 con algún cero. El error de BH de 3,2×10⁻¹⁴ es `3,230055e-14` |
| 12 | Biblioteca de guiones: 436 indexadas, 308 descargadas, 29.982 páginas | `2026-10-29/…-4/outputs/biblioteca_guiones/{Indice_maestro.csv, Manifiesto_archivos.csv}` | **Correcta y recontada**: índice 436 filas, manifiesto 308, formatos 252 pdf + 46 html + 10 txt, suma de páginas **29.982** |
| 13 | MolOR: 426 coincidencias de SMILES canónico y 1.237 receptores | `2026-11-07/…/outputs/auditoria_olfucktory/source_audit.json` | **Correcta**: `literal_SMILES_intersection_with_GSLF: 426`, `unique_seq_id_each: 1237`, `unique_canonicalSMILES_each: 543` |
| 14 | LM Studio: la memoria es una frase «repetida unas 500 veces» | `Codex/LMStudio-Workspace/memoria/entradas/` | **ERRÓNEA** (ver abajo) |

### Cifras erróneas o mal citadas

1. **«repetida unas 500 veces» (`ESTADO_resto` §8b y §10.11) → son 200, y no es una sola frase.**
   Hay dos archivos y **dos textos distintos** [demostrado]:
   `e65864ef….txt` (15.631 bytes) repite **200 veces** «PRUEBA AUTOMÁTICA DE MEMORIA LOCAL. Contenido
   sintético sin datos personales.»; `f2dda271….txt` (14.214 bytes) **no contiene esa frase**: es
   «Prueba técnica del archivado automático; no ejecutes herramientas.» seguida de **150
   repeticiones** de «Texto sintético para comprobar que un mensaje largo se guarda completo, sin
   datos personales.». El fondo del hallazgo (la memoria del asistente es sintética) **se mantiene**;
   el número y la descripción no.

2. **Ruta mal citada: el control peso/logP 0,620772** (`ESTADO_olfucktory`, resultado 4) **no está en
   `hnb08-outer-fijo/RESULTADOS.json`**, que solo contiene cuatro brazos (directa, híbrida, permutada,
   recalibrador). Vive en `2026-12-02/qui/work/computational_foundation_hnb08.md`, tabla «OOF
   histórico recalculado», fila `control_tonto_peso_logp` = **0.620772** [demostrado]. El valor es
   correcto; el archivo citado, no. Añadido de contexto del mismo documento: en esa tabla histórica la
   híbrida con bulbo (0,768733) queda **por encima** de la permutada (0,767906) — el orden se invierte
   en el experimento outer-fijo, que es el que vale, y conviene no mezclar las dos tablas.

3. **Contexto que corrige dos afirmaciones de ambos ESTADO sobre Leonardo** (no son cifras, sino la
   causa): `ESTADO_resto` §3 y §13 dan el puerto 22 por «bloqueo de red **local**» y
   `ESTADO_olfucktory` §8 por «certificado SSH caducado». El `status.json` del 22-dic dice otra cosa
   [demostrado]: el certificado se emitió y era **válido de 00:59 a 12:59 del 22-dic**, y **CINECA
   suspendió el acceso a los nodos de login el 18-dic por una vulnerabilidad crítica sin parche**, sin
   fecha firme de reapertura (aviso oficial verificado, `body_verified: true`). Lo que queda pendiente
   del lado del titular es la **autenticación EuroHPC/MyAccessID**, no el MFA ni el certificado.
   Consecuencia práctica: **renovar el certificado no desbloquea nada mientras CINECA no reabra**, y
   el plazo del 26-ene-2027 sigue corriendo.

### Cifras que no he podido comprobar

- El saldo real de Leonardo a día de hoy: la campaña del 22-dic **no pudo ejecutar `saldo`**. Las
  26.989 unidades son la medición del 2-dic, no de hoy.
- `0,732497`, `0,752195` y otras aparecen redondeadas en los ESTADO; el original guarda
  `0.7324969765…` y `0.7521951…`. Redondeo correcto, no error.
- Espacio libre en disco: hoy mido **699 MiB**. `ESTADO_olfucktory` dice 710 MiB y `ESTADO_resto`
  644 MiB; las tres son lecturas del mismo día en momentos distintos.

---

## 5. Correcciones aplicadas a los ESTADO

1. `ESTADO_resto.md` §1, §2 y §15: WeightLab e Interacciones **sí están en Codex**, en
   `2026-12-22/quiero-que-ejecutes-la-campa-a`, con sus cifras y el aviso de que AQUA/TRACE/Quantum
   siguen sin aparecer.
2. `ESTADO_resto.md` §3, §13 y `ESTADO_olfucktory.md` §8: la causa del bloqueo de Leonardo es la
   **suspensión de los nodos de login de CINECA del 18-dic**, no un bloqueo de red local ni un
   certificado caducado.
3. `ESTADO_resto.md` §8b y §10.11: **200 repeticiones** en un archivo y un segundo texto distinto con
   150, en lugar de «una frase repetida unas 500 veces».
4. `ESTADO_olfucktory.md` resultado 4: corregida la ruta del control peso/logP 0,620772.
5. `ESTADO_olfucktory.md` §10: `2026-11-07` ya no está «leído a medias»; añadidos los seis hallazgos
   de §2.2, con los 121 commits sin subir como riesgo nuevo.
6. `ESTADO_cambra.md` §9: añadido el bloque 56 (29/49/99 € no aprobados) y precisada la nota sobre los
   informes que faltan.
