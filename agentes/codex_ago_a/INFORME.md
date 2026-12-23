# Trabajo antiguo de Codex, 1 al 12 de agosto de 2026

Zona leída: `/Users/xavimartinezcontero/Documents/Codex/2026-08-01` a `2026-08-12`. Solo existen tres carpetas de fecha: **2026-08-03, 2026-08-11 y 2026-08-12**.

Etiquetas usadas:
- **Demostrado**: lo he recalculado o comprobado yo con los archivos.
- **Medido**: hay un registro de máquina incluido (JSON, log), que he leído pero no repetido.
- **Solo comunicado**: lo dice un informe y no lo puedo contrastar aquí.

Abreviaturas de ruta:
- `Z` = `/Users/xavimartinezcontero/Documents/Codex`
- `VAM` = `Z/2026-08-11/vam`
- `COPY` = `VAM/work/cambra-global-p1-p5-copy`
- `P1P5` = `VAM/work/cambra-global-p1-p5`

## 1. Lo esencial

1. Casi todo es **CAMBRA** (auditoría del coste de cobrar con tarjeta para comercios). Hay además dos diseños de juego y un manual de empresa.
2. **No hay nada de WeightLab, Interacciones, OLFUCKTORY, AQUA ni TRACE.** Lo confirmé buscando por contenido y por nombre; los únicos aciertos son casualidades (sumas de control en `package-lock.json` y el nombre `commandToolFormat`). Por eso no hay nada que marcar NUEVO, YA ESTÁ o CONTRADICE contra AUDITORIA_WEIGHTLAB.md o MATRIZ_INTERACCIONES.csv.
3. **La versión más nueva de CAMBRA no está en las carpetas visibles, sino dentro del Git de `P1P5`.** La referencia local `origin/main` llega al **27-sep-2026** (commit 212ce155, 3.482 commits), 486 por delante de la carpeta `COPY`, que se queda en el 17-ago. Se lee con `git show origin/main:<ruta>` sin tocar nada.
4. CAMBRA tiene mucho código y muchas pruebas, pero en lo leído **nunca llega a estar aprobado para producción** (`NOT_GO_READY`) ni enseña un solo ahorro real cobrado a un cliente.

## 2. Inventario

28.712 archivos contados (sin node_modules, .git ni cachés), 439,9 MB. 23.099 son duplicados exactos por SHA-256 y quedan 5.613 únicos. Hay 300 documentos redactados únicos (8,6 MB).

| Carpeta | Proyecto | Qué es |
|---|---|---|
| `Z/2026-08-03/stripe-visibility-diagnostic` | CAMBRA | Por qué Stripe no se veía en el panel |
| `Z/2026-08-03/cambra-project-handoff-notes` | CAMBRA | Traspaso del cierre del 9 de julio |
| `Z/2026-08-03/cambra-login-session-bug` | CAMBRA | Planes, tarifas, condiciones y diseño de informe (7 documentos) |
| `Z/2026-08-03/business-operating-system-methodology` | Business OS | 4 volúmenes Word y 4 presentaciones |
| `Z/2026-08-03/global-culture-game-design` | Pasaporte y POLYMATH | Dos documentos de diseño de juego |
| `Z/2026-08-11/files-mentioned-by-the-user-s/cambra-global` | CAMBRA | Repositorio base, 2.853 commits, hasta 11-ago |
| `VAM/outputs` | CAMBRA | Informes de entrega y ZIP de v0.90 a v0.97 |
| `VAM/work/cambra-global-main-5` | CAMBRA | Rama P11 suelta |
| `P1P5` | CAMBRA | Trabajo v0.97/v0.98 con 557 cambios sin confirmar; su Git guarda lo más nuevo |
| `COPY` | CAMBRA | Estado limpio del 17-ago (952e6f0b), ya subido a `origin/main` |
| `Z/2026-08-12/he-cerrado-todo-lo-ejecutable-cambra-2` | CAMBRA | Auditoría independiente de v0.97.0 |

Vacías: `Z/2026-08-03/cambra-adoption-forecast-2026`, `Z/2026-08-03/chunk-6-verification-seals-and-5c`, `Z/2026-08-11/ya`, `Z/2026-08-12/he-cerrado-todo-lo-ejecutable-cambra`.

Espacio: hay cinco `node_modules` que suman unos 2 GB (377 + 364 + 424 + 424 + 398 MB). Se regeneran con `npm ci`. No he borrado nada.

## 3. Comprobaciones hechas

| Qué | Resultado | Etiqueta |
|---|---|---|
| SHA-256 de los ZIP contra su archivo `.sha256` | 18 de 18 coinciden (uno de ellos es el mismo ZIP v0.98.0 guardado en dos sitios); otros 8 ZIP no traen `.sha256` | Demostrado |
| Pruebas de v0.97.0 (a52b6594) | 2.236 aprobadas en 169 archivos, recontadas en `vitest-raw.json` dentro del ZIP | Recuento demostrado; la ejecución es medida, no la repetí |
| Pruebas de v0.98.0 (`COPY`) | 4.472 aprobadas en 315 archivos, recontadas en `COPY/.release-evidence/vitest-raw.json` | Igual |
| ¿Valen las 4.472 para el último commit de `COPY`? | **No está probado.** Se ejecutaron el 17-ago a las 17:27 UTC y hay 15 commits posteriores | Demostrado |
| Los 3 fallos internos que denuncia la auditoría de v0.97.0 | **Ciertos los tres**: nombre "Final Production Seal" en package.json y "Final Production Proofs Candidate" en RELEASE.json; `manualRequirements` distinto de `pendingProductionRequirements`; los 4 bloqueos no están en la lista de pendientes | Demostrado |
| Evidencia del ZIP v0.97.0 | Ejecutada en el Mac (`darwin`), con `ciRunId` nulo en pruebas y compilación | Demostrado |
| Estructura en `COPY` | 300 carpetas de función, 264 entidades, 33 mercados (30 activos y FR/BE/NL protegidos) | Demostrado |
| Funciones físicas y rutas | 276 y 38 según RELEASE.json | Medido |
| Tabla de tarifas en `COPY` | 41 filas; solo ES (12) y FR (10) tienen país propio; 18 `verified: true` y 23 `false` | Demostrado |
| Paquete de tarifas v4 (agosto, en Git) | 548 filas, 30 países, 18 proveedores; 320 con URL y cita; 83 citas cortadas en 110 caracteres | Demostrado |

## 4. CAMBRA: cronología

| Versión | Fecha | Pruebas | Veredicto escrito |
|---|---|---|---|
| Cierre 9-jul | 9-jul | – | Ahorro de 326.108 €, sobre datos de prueba |
| P11 suelto | 11-ago | 646 | Sello técnico; legal NOT_READY |
| 0.90.0 a 0.92.0 | 11-ago | 2.061 a 2.113 | Bloqueado; recuperación, CI, producción y mundo real en FAIL |
| 0.94.0 | 11-ago | 2.157 | Radar Apollo real: 10 empresas miradas, 5 guardadas, 7 contactos candidatos, 0 envíos |
| 0.95.0 | 12-ago | 2.178 | 21 bloqueos externos |
| 0.97.0 | 12-ago | 2.236 | 11 de 15 puertas; auditoría independiente: **NO-GO** |
| 0.98.0 R0–R7 | 13/14-ago | 2.774 a 3.111 | 20 de 20 requisitos sin cumplir; 8 de 8 sellos sin emitir |
| 0.98.0 copia | 17-ago | 4.472 | Comprobación local pasa, sin sello |
| `origin/main` | hasta 27-sep | 356 archivos de prueba, total no comprobado | Sin RELEASE.json en Git; no sé su veredicto |

Salvo las filas 0.97.0 y 17-ago, los totales de pruebas son solo comunicados. Los informes están en `VAM/outputs`.

### 4.1 El dinero

- **326.108 € no es un ahorro real.** Sale de cuentas de prueba de Stripe: 19 movimientos, 133.774 € y 4.449 € de comisiones en 2 días, extrapolados unas 180 veces a 23,6 M€. La tarifa "óptima" del 1,90 % es una tabla fija que el propio documento llama débil. Ruta: `Z/2026-08-03/cambra-project-handoff-notes/outputs/CIERRE_CAMBRA_09jul2026.md`.
- Solo hay ahorro frente a proveedores de tarifa plana; frente a interchange++ es 0 € (solo comunicado, `pricing_PSP_FR_lote1` en `cambra-login-session-bug/outputs`).
- En el lote francés, solo Payplug (1,5 % + 0,25 €) se verificó literalmente; el resto es borrador.
- Precio: 25 % del ahorro verificado durante 24 meses. En agosto la versión 2 decía 25 % y luego 15 %; desde `2026.09.10-recover-unified-25` es **25 % los 24 meses** (Git de `P1P5`, `src/docs/RECOVER_ECONOMICS_V2_LEGAL_DRAFT.md`). Sigue sin aprobación legal.

### 4.2 Mercados: el alcance cambió

| Fecha | Alcance | Ruta |
|---|---|---|
| 13-ago | 33 mercados: 30 activos y FR/BE/NL protegidos | `COPY/config/europe-markets.json` |
| 20-ago | **10 activos**: ES IT PT GB GR HR DE PL CZ CY; FR/BE/NL bloqueados por licencias | Git de `P1P5`: `AUDIT_LAUNCH_PRE.md` y `config/europe-markets.json` |

Los informes que hablan de "30 mercados" quedan superados.

Foto de producción del 20-ago (solo comunicada, `AUDIT_LAUNCH_PRE.md`): 18 marcas registradas (12 no demo), 30 diagnósticos de entrada, 20 resultados y 8 extractos. No prueba que haya clientes de pago. La tabla viva tenía 52 tarifas.

### 4.3 Tarifas: el hueco y lo que se cargó

1. El 16-ago se declara que 28 mercados no tienen tarifas propias y que "no se deben inventar" (`COPY/src/docs/RATE_TABLE_COVERAGE_GAP_30_MERCADOS.md`).
2. Pero en el mismo árbol, `COPY/research/external/2026-08-13/originals/deep-research-report 8.md` ya proponía tarifas públicas para 9 países más: IT, PT, GB, BE, DK, NO, SE, CH y PL. Son **candidatas de una investigación con IA, sin reverificar**.
3. El 22-ago una auditoría dice **NO-GO** al paquete de 548 tarifas por citas cortadas y pruebas ausentes (`docs/CAMBRA_BASE44_PACK_AUDIT_2026-08-22.md`, Git de `P1P5`).
4. El 27-ago el paquete **se carga en el código igualmente** (commit d2a3e20b) con los mismos defectos: sigue habiendo 83 citas cortadas y solo 320 filas con URL y cita. La atenuación es real: todas las filas entran como `active: false` y los 9 conflictos quedan en cuarentena. Aun así, una prueba fija que 288 filas son aptas para el cálculo v4. Busqué ese campo (`calculation_eligible_v4`) en el código del 27-sep y, fuera del archivo generado, solo lo usa una prueba: no veo que el cálculo v4 esté encendido.
5. La línea base cubre 8 de los 10 mercados de lanzamiento: faltan **DE y GB**.

### 4.4 Investigación externa de agosto

Hay 11 archivos, 9 únicos (`COPY/research/external/2026-08-13/originals`). Fallo de fondo: **cada informe usa otra lista de "33 países"**.

| Informe | Lista usada | ¿Coincide con el registro (incluye Andorra)? |
|---|---|---|
| 3 (corpus de documentos) | UE-28 + IS LI NO CH + Mónaco | No |
| 6 (negociación) | UE-27 + IS NO CH + Serbia, Turquía y Reino Unido | No |
| 7 y 9 (ventas y economía por país) | UE-27 + AELC + Reino Unido + Turquía | No |
| 8 (tarifas) | La del registro | Sí |

Ideas aprovechables, todas solo comunicadas:
- No comparar una tarifa completa (1,49 %) con el tope de interchange (0,20 %): inflaría el ahorro.
- Umbrales públicos para negociar: Mollie más de 100.000 €/mes; Braintree Reino Unido más de 50.000 £/mes; SumUp desde 10.000 €/mes en varias páginas. Dependen de país, producto y fecha.
- Casi no hay pruebas públicas de que un proveedor baje el precio para retener a quien amenaza con irse. Esto debilita el supuesto central de una renegociación fácil.
- El paquete R9 con 33 fichas de país, citado por el informe 9, **no está**.

### 4.5 Fallos de seguridad y honestidad

- **Repositorio público y rama principal sin proteger** a 21-ago (`docs/GITHUB_ADMIN_HARDENING.md`, Git de `P1P5`). El documento avisa además de revisar un posible token personal. Hay que mirar si sigue así.
- El 17-ago se corrigieron 3 fallos críticos: una ruta sin autenticar que podía gastar claves de IA, vulnerabilidades marcadas como resueltas sin prueba, y una tarifa sin cotizar valorada como 0 (salía nota 94). Ruta: `COPY/src/docs/AUDIT_TOTAL_REPORT_V1.md`. Quedaban 15 hallazgos anotados sin corregir y 50 sin verificar; parte se corrigió esa noche.
- Seis módulos construidos y probados no los llamaba nadie.
- Riesgo real descrito en `COPY/SPEC_PIPELINE_NEGOCIACION.md`: asociar respuestas de correo solo por dirección puede mezclar clientes.
- El enriquecimiento de empresas no hacía nada hasta el arreglo del 16-ago (`COPY/src/docs/Decision_Log_Discovery_V2_Fix.md`).
- 20 idiomas nuevos con paridad de 1.349 claves, pero **ninguno revisado por una persona nativa** (`COPY/src/docs/Decision_Log_I18N_30_MERCADOS.md`).

### 4.6 Los 12 requisitos pendientes a 17-ago

De `COPY/RELEASE.json`: CI remoto del código final; alerta grave real; igualdad con Base44; identidad y SLO de 30 días; 8 sellos; reverificar la investigación; paquete R9; entrega de correo (SPF, DKIM, DMARC); ciclo de bajas y quejas; control del fundador; copia y restauración reales; corpus real de documentos FR/ES/EN. No sé cuáles se cerraron después. Entre el 31-ago y el 1-sep hay bastante trabajo en copias de seguridad.

## 5. Los otros proyectos

### Business OS
Manual para dirigir una empresa por país, 14-jul-2026. Entregados 4 volúmenes (00 a 03) de los 18 previstos (00 a 17). La empresa **LUMEN Paris y todas sus cifras son ficticias**; no valen como prueba. Lo reutilizable es el método: construir el año sumando bloques con dueño, prueba y fecha, y lanzar en 8 fases.

### Pasaporte y POLYMATH
Dos versiones del mismo juego de cultura general.

| | Pasaporte (v1) | POLYMATH (v2.0) |
|---|---|---|
| Unidad | 195 países × 5 estrellas | Categorías, temas y subtemas |
| Identidad | Pasaporte | Mapa de Maestría |
| Rival | Fantasma asíncrono | Fantasma asíncrono |
| Clasificaciones | 2 | 2 (por categoría y global) |
| Contenido | Ámbitos culturales | Hechos con fuente, 7 agentes de IA y revisión humana |

POLYMATH sustituye a Pasaporte. Es solo diseño: no hay prototipo ni prueba con jugadores. Su propio plan manda probar primero con 15–20 personas y preguntas hechas a mano, sin IA. Rutas: `Z/2026-08-03/global-culture-game-design/outputs/POLYMATH_GDD.pdf` y `pasaporte_gdd.html`.

## 6. Contradicciones a tener en cuenta

| Dice | Pero |
|---|---|
| STATE_OF_CAMBRA: 302 archivos de prueba | El registro da 315 |
| STATE_OF_CAMBRA: 2.982 commits | `COPY` tiene 2.996 (hubo commits después) |
| STATE_OF_CAMBRA: falta subir a GitHub | 952e6f0b figura en `origin/main`: se subió |
| README: 28 rutas | RELEASE.json: 38 |
| v0.97.0 "Final Production Seal" (package.json) | RELEASE.json: `NOT_GO_READY` |
| Paquete de tarifas NO-GO (22-ago) | Cargado inactivo el 27-ago |

## 7. No leído

- Vol01, Vol02 y Vol03 de Business OS: solo principio, índice y presentaciones. Presentación del Vol00: no.
- Pasaporte: sus últimos 10 KB. PDF de Pasaporte: no contrastado con el HTML.
- Informes de investigación: resumen y apertura de los 9; el 8 y el 9 casi enteros; el resto no.
- `COPY/src/docs/Decision_Log.md` (270 KB), PRODUCTION_FUNCTIONS.md, normalizers-contracts.md y la mayoría de los 82 registros de decisiones: no. KNOWN_DEBT.md: títulos y final.
- Los 486 commits del 17-ago al 27-sep: solo fechas, títulos y 6 documentos. El código no se ha revisado.
- Código, 11 PDF y 156 imágenes: solo propósito o recuento. `_build` de Business OS, no.
- No se ha ejecutado ninguna prueba de CAMBRA ni se ha consultado GitHub, Base44 o Stripe: las reglas lo prohibían (sin red, solo lectura).
- No se ha encontrado ni abierto ningún archivo de claves.
- Páginas de terceros descargadas: no he visto. Los informes "deep-research" son encargos, no artículos.
