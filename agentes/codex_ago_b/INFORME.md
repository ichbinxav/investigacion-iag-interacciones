# Trabajo antiguo en Codex, del 13 al 31 de agosto de 2026

Zona leída: `/Users/xavimartinezcontero/Documents/Codex/2026-08-13` a `2026-08-31`. Solo lectura: no se ha modificado ni ejecutado nada de ahí.

## 1. Lo esencial

- **Casi todo es CAMBRA**, el software que audita lo que un comercio europeo paga por cobrar con tarjeta. Hay además un bloque aparte: la comparación de 25 informes de IA sobre "investigación avanzada".
- **No hay nada de WeightLab, Interacciones, OLFUCKTORY, AQUA ni TRACE.** Se buscaron esos nombres en los archivos de texto únicos (md, txt, py, json, html, csv) y no salió ninguna mención del proyecto. TRACE solo se buscó junto a la palabra "proyecto", porque "trace" es una palabra corriente en el código. No se buscó dentro de docx, xlsx ni pdf en esa pasada.
- **CAMBRA es un repositorio grande y muy probado en local, no un producto validado con clientes.** La última evidencia guardada (8 de septiembre) son 4.915 pruebas, todas superadas, y su propio veredicto es `NOT_GO_READY`.
- **Los datos reales eran mínimos** el 20 de agosto: 12 marcas no demo y ningún extracto observado que alimente tarifas.
- **El paquete de tarifas v4 se subió, pero inactivo.** Las 557 filas de tarifas y cuarentena llevan `active: false`: no mejora todavía ninguna comparación hecha a un comercio.

Etiquetas usadas:

| Etiqueta | Qué quiere decir aquí |
|---|---|
| demostrado | lo he recalculado o contado yo sobre los archivos |
| medido | hay un registro de máquina guardado y lo he leído, sin repetir la medición |
| comunicado | solo lo afirma un documento |

## 2. Carpetas

Total sin dependencias ni cachés: 24.822 archivos, 557.649.971 bytes, **6.020 archivos distintos por SHA-256** (el resto son copias).

Base común de las rutas: `/Users/xavimartinezcontero/Documents/Codex/`

| Carpeta | Tamaño en disco (con dependencias) | Proyecto | Qué es |
|---|---|---|---|
| `2026-08-13/aq` | 434 MB | CAMBRA | Auditoría de la versión 0.97 sobre búsqueda de clientes y memoria. Informe en `outputs/CAMBRA-auditoria-discovery-memoria-2026-08-13.md` |
| `2026-08-13/quier` | 0 | – | Vacía |
| `2026-08-13/referenced-chatgpt-conversation-this-is-an` | 33 MB | CAMBRA | Cuatro especificaciones maestras de "inteligencia" (853.616 bytes) en `outputs/` |
| `2026-08-13/referenced-chatgpt-conversation-this-is-an-2` | 160 KB | CAMBRA | Quinta especificación: aprendizaje y fábrica de modelos (6.551 líneas) |
| `2026-08-13/referenced-chatgpt-conversation-this-is-an-3` | 0 | – | Vacía |
| `2026-08-13/yaml-entrega-1-resumen-ejecutivo-2` | 181 MB | 25 investigaciones | Comparación de 25 informes de IA, matriz Excel y documento integrador |
| `2026-08-16/manda-un-email-outlook-con-esto` | 0 | – | Vacía |
| `2026-08-23/contin-a-el-proyecto-cambra-desde` | 967 MB | CAMBRA | Trabajo principal, siguió hasta el 10 de septiembre: repositorio, copias de la versión publicada, copia de 300 funciones y dos entregables |
| `2026-08-26/mir` | 0 | – | Vacía |

Dentro de `2026-08-23/contin-a-el-proyecto-cambra-desde`:

| Ruta | Qué es |
|---|---|
| `work/cambra-final-fix` | Repositorio principal. 3.313 commits, último `3ecabc43` del 8 de septiembre |
| `work/cambra-live-20260910` | Copia de la versión publicada. 574 commits, último `08a78a9` del 10 de septiembre |
| `work/eject-current` | Copia anterior, 23 de agosto |
| `work/cambra-base44-remote-snapshot-20260906-2050` | Copia remota del 6 de septiembre |
| `work/live-snapshots` | Fotos de datos publicados, 26 y 27 de agosto |
| `cambra-remote-functions-backup-2026-09-01` | Copia de 300 carpetas de funciones |
| `outputs/CAMBRA_SEO_ROUTE_EXPOSURE_REPORT_2026-08-26.md` | Informe de páginas visibles en buscadores |
| `outputs/CAMBRA_Tecnologia_y_Capacidades_2026.docx` | Descripción técnica, 9 de septiembre |

En las secciones siguientes, `REPO` es `/Users/xavimartinezcontero/Documents/Codex/2026-08-23/contin-a-el-proyecto-cambra-desde/work/cambra-final-fix`.

## 3. Comprobaciones hechas

| Qué se comprobó | Resultado | Etiqueta | Archivo |
|---|---|---|---|
| Pruebas del 8 de septiembre | 4.915 superadas de 4.915, 354 archivos. Coincide con `RELEASE.json`. No las he repetido | medido | `REPO/.release-evidence/vitest-raw.json` |
| Veredicto de la versión | `NOT_GO_READY`; piloto, sello de producción y validación real en `false`; 12 requisitos pendientes | medido | `REPO/RELEASE.json` |
| Huella del ZIP de entrega | Coincide (`ff3f0193…`). Contiene un árbol **anterior**: 4.820 pruebas, no 4.915 | demostrado | `REPO/.release-artifacts/CAMBRA-v0.98.0-repository-verified-NOT_GO_READY.zip` |
| Paquete de tarifas | 548 filas, 30 países, 18 proveedores, 0 duplicados | demostrado | `REPO/config/payments-rate-pack-v4/rates_merged.csv` |
| Evidencia de las tarifas | 320 filas con enlace y cita; 225 sin enlace web; 211 sin cita; 83 citas cortadas justo en 110 caracteres; confianza vacía en las 548 | demostrado | mismo archivo |
| Estado de las tarifas al cargarse | 0 filas activas, 557 inactivas (548 tarifas + 9 bloqueadas) | demostrado | `REPO/base44/shared/generated/paymentsRatePackV4.ts` |
| Clasificación que da el propio paquete | 271 verificadas con cita, 148 con enlace por revisar, 77 con referencia, 46 sin cita, 6 sin fuente; 288 aptas para cálculo | medido | `REPO/config/payments-rate-pack-v4/manifest.json` |
| Línea base de coste por país | 41 filas y **ninguna de Alemania ni Reino Unido**, que están en los 10 mercados de lanzamiento. En CY, GR, HR y PL la línea base del pequeño comercio pone `NO_ENCONTRADO` | demostrado | `REPO/config/payments-rate-pack-v4/linea_base_10_v2.csv` |
| Requisitos de las especificaciones | 538 requisitos, los 538 sin empezar a evaluar; 892 pruebas de aceptación, las 892 `NOT_RUN`; 20 puntos críticos, los 20 `NOT_MET`; 8 sellos, los 8 `NOT_SEALED` | demostrado (recuento) | `REPO/config/intelligence/*.v2.json` |
| Huellas de tres especificaciones | CIV2, ALIF y CPIC coinciden con las que cita la de orquestación | demostrado | `2026-08-13/referenced-chatgpt-conversation-this-is-an/outputs/` |
| Versión publicada frente al repositorio | 204 archivos distintos; la publicada no trae `RELEASE.json` ni carpeta de evidencia | demostrado | `work/cambra-live-20260910` |
| Informes de IA sin enlaces | 14 de 25 no tienen ninguna dirección web | demostrado | `2026-08-13/yaml-entrega-1-resumen-ejecutivo-2/work/inv_hechas` |

**Matiz sobre las 271 tarifas "verificadas con cita".** Las 83 citas cortadas son todas de filas `primary_verified` con enlace. La etiqueta "verificada" significa que hay enlace y cita, no que alguien haya vuelto a abrir la página.

## 4. Hallazgos por tema

### 4.1 Búsqueda de clientes y memoria (13 de agosto, versión 0.97)
Fuente: `2026-08-13/aq/outputs/CAMBRA-auditoria-discovery-memoria-2026-08-13.md`. Es una lectura de código, sin ejecutar el sistema. Todo comunicado.

- Muchos filtros visibles no se aplicaban; al proveedor externo solo llegaba el primer valor de sector, tamaño y tecnología.
- Pedir 1.000 candidatos quedaba limitado a 100 por país, y solo se puntuaban 50.
- La búsqueda manual se detenía si se cerraba la pestaña.
- La memoria de correo eran los últimos 20 mensajes del mismo hilo, 3.000 caracteres cada uno.
- No había modelo propio entrenado ni búsqueda semántica. "Aprender" eran estadísticas por grupo con 3 casos o más.

El 16 de agosto se arreglaron en código tres fallos confirmados: el enriquecimiento de empresas no hacía nada, el relevo de Apollo a Instantly no podía activarse, y aceptar un candidato no lo movía de fase. Fuente: `REPO/src/docs/Decision_Log_Discovery_V2_Fix.md`. Comunicado; no hay prueba con proveedores reales.

### 4.2 Auditoría total y lanzamiento
| Hallazgo | Cifra | Etiqueta | Fuente en `REPO` |
|---|---|---|---|
| Auditoría total, 17 de agosto | 130 candidatos: 35 verificados, 6 descartados, **50 sin verificar**; 14 arreglados y 15 anotados sin arreglar | comunicado | `src/docs/AUDIT_TOTAL_REPORT_V1.md` |
| Fallos críticos arreglados | 3: gasto de IA sin iniciar sesión; vulnerabilidades marcadas como resueltas al fallar GitHub; tarifa ausente contada como 0, con nota 94/100 | comunicado | mismo archivo |
| Módulos construidos y probados que nadie llama | 6 | comunicado | mismo archivo |
| Pruebas que solo miran texto del código | cerca del 32 % | comunicado | `CODEX_MASTER_PROMPT.md` |
| Lanzamiento recortado | de 30 a 10 mercados: ES IT PT GB GR HR DE PL CZ CY. FR, BE y NL, parados por licencias | comunicado | `AUDIT_LAUNCH_PRE.md` |
| Datos reales a 20 de agosto | 18 marcas (12 no demo), 30 entradas y 20 resultados de análisis, 8 extractos importados, 0 tarifas observadas en extractos | comunicado | mismo archivo |

### 4.3 Tarifas
- 16 de agosto: 41 filas; solo España (12) y Francia (10) tenían país propio. Los otros 28 mercados usaban 220 puntos básicos con margen de ±35 %. Comunicado, `src/docs/RATE_TABLE_COVERAGE_GAP_30_MERCADOS.md`.
- 22 de agosto: la auditoría del paquete dice **NO-GO**. Comunicado, `docs/CAMBRA_BASE44_PACK_AUDIT_2026-08-22.md`.
- 27 de agosto: el paquete se sube igualmente (commit `d2a3e20b`), con los valores del CSV sin corregir, pero **inactivo** y con 9 filas en cuarentena. El motor antiguo no lo usa "hasta que haya una selección v4 por dimensiones". Es una solución prudente: no contradice el NO-GO, pero tampoco lo resuelve.
- Antes de la carga había 52 filas publicadas: 22 verificadas y 30 no. Medido, `work/live-snapshots/2026-08-27-pre-rate-pack/PaymentsRateTable.json`.

### 4.4 Páginas públicas
132 páginas eran indexables, también las de administración. Tras el arreglo quedan 14 direcciones en el mapa del sitio y pasan 75 de 75 pruebas. Límite declarado: la plataforma sigue devolviendo código 200 en rutas privadas o inexistentes. Comunicado, informe SEO del 26 de agosto.

### 4.5 Recuperación, legal y seguridad
- Objetivo ante desastre: perder como mucho 24 h de datos y volver en 8 h. Hay constancia de una copia verificada del 26 de agosto, pero **ninguna restauración real probada**. `src/docs/CAMBRA_DISASTER_RECOVERY.md` y `work/live-snapshots`. Comunicado.
- Recover V2 (25 % el primer año, 15 % el segundo) no tiene aprobación legal; está vigente el 25 % durante 24 meses. El contrato de tratamiento de datos sigue pendiente de revisión legal.
- Factura electrónica: 4 puntos abiertos, con prioridad alta en Rumanía y Francia. Norma europea ViDA: 1 de julio de 2030. Comunicado; conviene que lo vea un asesor.
- El 21 de agosto el repositorio de GitHub figuraba **público y con la rama principal sin proteger**. No comprobado si sigue así.

### 4.6 Especificaciones de "inteligencia"
Son diseño, no resultados. No hay modelo entrenado, conjunto de datos ni predicción en producción: los cinco registros están vacíos a propósito. Las especificaciones recogen 20 contradicciones bloqueantes; por ejemplo, datos ausentes convertidos en cero, grupos mínimos de 5 frente a 10 por privacidad, y rangos llamados "calibrados" sin calibración. El límite `>=5` lo he visto en el código del 13 de agosto (`2026-08-13/aq/work/repo-audit/cambra-global-p1-p5/base44/functions/intelligenceAccess/entry.ts`, línea 9); los documentos posteriores declaran 10.

### 4.7 Las 25 investigaciones
- Resultado: 16 aportaciones recomendadas (9 prioritarias, 6 medias, 1 baja). Mejor puntuadas: R9 4,76; R13 4,75; R17 4,65. Son notas de criterio, no medidas. Fuente: `outputs/auditoria_comparativa_25_investigaciones.docx`.
- R19 se apoyaba en un artículo retirado el 24 de septiembre de 2024 (Protzko y otros). Comunicado.
- **Aviso.** El documento integrador entiende "Cambra" como la Cambra de Comerç de Barcelona, y lo declara como supuesto de trabajo. Creo que es una confusión con tu empresa CAMBRA. Es una inferencia mía: confírmalo antes de usarlo.

## 5. Cifras que no casan entre documentos

| Tema | Versiones | Lectura |
|---|---|---|
| Número de pruebas, 13 de agosto | 2.249 y 2.251 | Dos documentos del mismo día, sin explicar |
| Número de pruebas, 17 de agosto | 4.415 (311 archivos) y 4.472 (315); la tabla del segundo dice 302 | Sin explicar |
| Número de pruebas, después | 4.786 (26 ago), 4.820 (ZIP), 4.915 (8 sep), 4.950 (9 sep) | Crece con el tiempo; la última con registro que he leído es 4.915 |
| Requisitos de las especificaciones | 177 (fase 0) y 538 (libro v2) | Son dos inventarios distintos; vale el más reciente |
| Mercados | 33, 30 y 10 | 33 en registro, 30 activos, 10 de lanzamiento |
| Investigación propia | "25–26" y 11 originales (9 distintos) | El 14 de agosto el fundador fijó 11, según `src/docs/Decision_Log_REMEDIATION_R6.md` |
| Fichas de investigación | un informe citaba un ZIP que no existe | No contar con él |

## 6. Resultados desfavorables

1. No he encontrado evidencia de ningún comercio real que haya completado el recorrido entero.
2. 0 de 538 requisitos evaluados y 0 de 892 pruebas de aceptación ejecutadas.
3. La versión publicada del 10 de septiembre no es la que se probó el 8.
4. Las 548 tarifas nuevas están inactivas y el defecto de evidencia sigue en el CSV.
5. No hay línea base de Alemania ni Reino Unido.
6. 50 hallazgos de la auditoría total nunca se verificaron.
7. Nunca se ha probado una restauración real.
8. 6 módulos terminados no están conectados.
9. La parada de emergencia y el control del fundador no tienen ejercicio real que los cierre.
10. 14 de los 25 informes de IA no se pueden comprobar por falta de enlaces.
11. El corpus de investigación de CAMBRA tiene 36 enlaces válidos frente a 323 citas opacas; todas sus fichas están sin verificar. Comunicado.

## 7. Pendientes, por orden sugerido

1. Decidir qué versión manda, la publicada o el repositorio, y repetir las pruebas sobre ella.
2. Comprobar si el repositorio de GitHub sigue público y sin protección.
3. Llevar un comercio real de principio a fin.
4. Rehacer la evidencia de tarifas: citas completas, enlaces y las 148 filas por revisar. Después, activar.
5. Conseguir línea base de DE y GB.
6. Hacer una restauración real y medir el tiempo.
7. Verificar o descartar los 50 hallazgos abiertos.
8. Cerrar la revisión legal: Recover V2, tratamiento de datos, factura electrónica y licencias en FR, BE y NL.
9. Conectar o retirar los 6 módulos sueltos.
10. Reunir documentos reales anonimizados en francés, español e inglés para medir el lector de facturas.
11. Aclarar a qué "Cambra" se refiere el documento de las 25 investigaciones.

Los 12 requisitos exactos para producción están en `REPO/RELEASE.json`.

## 8. WeightLab e Interacciones

Sin elementos que marcar como NUEVO, YA ESTÁ o CONTRADICE. Tampoco aparece CAMBRA en `AUDITORIA_WEIGHTLAB.md` ni en `MATRIZ_INTERACCIONES.csv`: 0 líneas en ambos.

## 9. Qué no he leído

| Qué | Por qué |
|---|---|
| Cuerpo completo de las 5 especificaciones (cerca de 1 MB) | Volumen; leídos estado actual, control, inicio y cierre |
| `KNOWN_DEBT.md` y `OPERATIONS_STATUS.md` | Solo el principio y, del primero, los títulos |
| `Decision_Log.md` (270 KB), `PRODUCTION_FUNCTIONS.md` y registros antiguos | Heredados de antes de esta zona |
| Registros `REMEDIATION` R2 a R6 | Solo el principio; R7 no |
| Registros `CAMPAIGNS`, `COMMAND`, `DASHBOARD` (salvo C14), idiomas y tratamiento de datos | Volumen |
| Encargos de negociación, idiomas y búsqueda | Solo la primera parte; son encargos, no resultados |
| Los 25 informes de IA uno a uno | Leído el documento comparativo entero y el principio de los tres análisis; enlaces contados en todos |
| Documento integrador | Leídas las secciones 00 a 04, el final de la 08 y las tesis; no todas las fichas |
| Matriz Excel, documento base y 9 investigaciones originales | No abiertos; resumidos en otros documentos |
| Código fuente | Solo consultas puntuales |
| Imágenes y PDF de maquetación | Son vistas de los docx |
| `.env.local` de `cambra-live-20260910` | No abierto a propósito; puede contener claves |
