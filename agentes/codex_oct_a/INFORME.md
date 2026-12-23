# Informe de la zona Codex 2026-10-01 a 2026-10-07

Etiquetas de las cifras:
- **MEDIDO**: lo he recalculado yo hoy con los archivos de la carpeta.
- **ARCHIVADO**: está en un JSON o registro de la carpeta; he comprobado que el archivo lo dice, no he repetido la prueba.
- **COMUNICADO**: solo lo afirma un informe redactado.
- No hay nada «demostrado» en sentido fuerte en esta zona: no hay ninguna prueba repetida por mí ni aceptación en producción.

Abreviaturas de ruta:
- `B` = `/Users/xavimartinezcontero/Documents/Codex/2026-10-04/entra-en-cambra-el-copy-el`
- `V` = `/Users/xavimartinezcontero/Documents/Codex/2026-10-04/referenced-chatgpt-conversation-this-is-an`

## 1. Qué hay, en corto

- De las siete fechas pedidas **solo existe la carpeta 2026-10-04**. Las del 01, 02, 03, 05, 06 y 07 no existen (comprobado con `ls`). El trabajo de los días 5 a 7 está dentro de la del 4.
- **Todo es un solo proyecto: CAMBRA**, app de club social y guía de París hecha en Base44, más un vídeo de marca de 6 segundos.
- **No hay nada de WeightLab, Interacciones, OLFUCKTORY, AQUA ni TRACE.** `grep` de esos nombres en toda la zona da 0 resultados. `CAMBRA` tampoco aparece en `AUDITORIA_WEIGHTLAB.md` ni en `MATRIZ_INTERACCIONES.csv`. Las marcas NUEVO / YA ESTÁ / CONTRADICE no tienen a qué aplicarse aquí.
- El trabajo llega al «Bloque 57» (7 de octubre): app muy construida y probada con datos simulados, **nunca publicada**, sin cobros y sin socios comerciales firmados.

## 2. Inventario (MEDIDO)

| Concepto | Valor |
|---|---|
| Archivos (sin node_modules, .git, .venv, site-packages ni cachés) | 11.634 |
| Tamaño | 1.183,5 MB |
| Duplicados exactos por SHA-256 | 8.445 (73 %) |
| Archivos únicos | 3.189 (656,2 MB) |

| Ruta | Archivos | MB | Qué es |
|---|---|---|---|
| `B` | 11.250 | 513,6 | Proyecto CAMBRA completo |
| `B/outputs` | 80 sueltos + `cambra-fotos/` | ~207 | Entregables: auditoría PDF de 18 páginas, tres HTML, dos ZIP de fotos, capturas |
| `B/work` | la mayoría | ~308 | Un subdirectorio por bloque, casi siempre con copia repetida del código (`baseline`, `edit`, `deployed`) |
| `B/work/photos` | — | ~135 | Trabajo de fotografía |
| `B/docs/city-club` | 2 | <1 | `PERFORMANCE55_REPORT.md` y `PERFORMANCE55_CHECKS.json` |
| `B/tmp/pdfs` | 2 | <1 | Documento fiscal de la empresa (no se copia aquí) |
| `V/outputs` | 3 | 2,1 | Vídeo final 16:9 y 9:16, y página de muestra |
| `V/work` | 381 | ~668 | Guiones del vídeo, 360 fotogramas PNG (618 MB) y ffmpeg de terceros (49 MB) |

### Espacio en disco
Los 360 fotogramas ocupan 618 MB en `V/work/frames-wide` y `V/work/frames-vertical`. Los dos MP4 finales ya existen.
**Ojo antes de borrarlos:** `V/work/render.py` lee dos PNG de logotipo de una carpeta temporal del sistema que **ya no existe** (comprobado). No se pueden regenerar idénticos con ese guion tal cual; harían falta los logos originales. Decide el usuario. Yo no he borrado nada.

`B/outputs/cambra-fotografias-alta-calidad.zip` (68,7 MB) y `cambra-fotografias-web.zip` (3,3 MB): 36 de los 38 archivos de cada uno son idénticos a fotos ya sueltas en `B/outputs/cambra-fotos` (MEDIDO). Los otros dos son `metadatos.json` y `LEEME.txt`.

## 3. Documentos que mandan (leer en este orden)

| Documento | Para qué |
|---|---|
| `B/work/audit56/edit/CAMBRA_CITY_CLUB_WORK.md` | Registro acumulado, el más completo (121 KB). Sustituye a las copias antiguas |
| `B/work/audit56/edit/docs/city-club/VISUAL_DEPTH_57_REPORT.md` | Último bloque |
| `B/work/audit57/final-verification.json` | Última verificación archivada |
| `B/work/audit53/edit/docs/city-club/ACCOUNT_ERASURE_53_RUNBOOK.md` | Cómo borrar una cuenta de verdad, diez pasos |
| `B/work/audit53/edit/docs/city-club/LEGAL_LAUNCH_52_REVIEW.md` | Pendientes legales |
| `B/work/audit43/edit/docs/city-club/CONSUMER_SIMPLIFICATION_52_REPORT.md` | Qué hace cada pantalla y qué falta aceptar |
| `B/work/source/docs/city-club/BUILD_V3_ES_2026-10-02.md` | Especificación vigente del producto |
| `B/outputs/auditoria-cambra-2026-10-04.pdf` | Auditoría inicial |
| `B/work/audit39/baseline/CAMBRA_DISCOVERY_HANDOFF.md` y otros `CAMBRA_DISCOVERY_*.md` | Traspaso de la **app original** a 27 de septiembre. Histórico |

## 4. Decisiones de producto

- App de trabajo: `CAMBRA (Copy)`. La original no se toca.
- Regla de tres capas: aparecer en Discovery ≠ ser socio comercial ≠ dar acceso a miembros.
- Cinco pestañas finales: Discovery, Tops, YOU, Social, Access.
- Lanzamiento previsto en enero de 2027, solo París. Objetivo inicial de unos 100 miembros de pago en 8–12 semanas.
- Mínimo para el piloto: 1 hotel ancla, 8 restaurantes, 3 locales de noche, 2 de bienestar y 3 de cultura.

Precio de la membresía (COMUNICADO):

| Versión | Mes | Año | Alta |
|---|---|---|---|
| V1 y V2 (hipótesis) | 60 € | 600 € | — |
| V3 (referencia acordada) | 69 € | 690 € (57,50 €/mes; ahorro 138 €) | — |
| Bloque 28 | 69 € | 690 € | +100 € una sola vez (primer pago 169 o 790 €) |

Cambios de rumbo: listas y Social fueron gratis, luego solo para miembros (bloque 19) y otra vez gratis (bloque 37). Vale lo último. El lema, las categorías y la navegación cambiaron muchas veces.

## 5. Cifras comprobadas

| Afirmación | Resultado de mi comprobación | Etiqueta |
|---|---|---|
| Bloque 57: 1.375 pruebas, 0 fallos; 36 familias, 63 copias, 0 desvíos | El JSON lo dice. El registro original estaba en `/tmp` de la máquina remota y **no está en la carpeta** | ARCHIVADO |
| Bloque 55: 1.246 pruebas, 0 fallos | El JSON lo dice, pero **el único registro completo local** (`B/work/audit55/local-full-tests55.log`) da **1.234 aprobadas y 4 falladas de 1.238** | DISCREPANCIA |
| Navegación ya cargada: 199–355 ms, 10 muestras | Coincide con `B/work/audit55/browser-measurements.json` | ARCHIVADO |
| Primera carga: 3.562 ms hasta la primera colección | Coincide; `alwaysSubsecond: false` | ARCHIVADO |
| 36 fotos web, 3.324.696 bytes | Exacto | MEDIDO |
| 34 fotos retocadas | Exacto, 65.865.395 bytes | MEDIDO |
| 35 colecciones | 35 filas en `B/work/discovery27/collection-table.md` | MEDIDO |
| Mapa web con 50 direcciones, incluidas privadas | 50 en `B/work/http-audit-extra.json`; 6 contienen `/admin` | MEDIDO |
| Una dirección inventada responde 200 en vez de 404 | Coincide en el mismo JSON | ARCHIVADO |
| Vídeo de 6 s, 1920×1080 y 1080×1920 | Exacto según los metadatos | MEDIDO |

Sobre los 4 fallos: tres dicen que los paquetes generados del servidor estaban desactualizados respecto al código («artifact is stale») y el cuarto es el archivo `owner-release.test.mjs`, que falla sin detalle en el resumen. Puede ser un estado intermedio previo al cierre; con lo que hay en la carpeta **no puedo confirmarlo**.

## 6. Catálogo

| Momento | Cifra | Fuente |
|---|---|---|
| App original, 27 sep | 1.514 lugares; 449 enlazados, 609 candidatos, 456 pendientes; 54 colecciones, solo 33 con contenido; 0 listos para producción según el propio archivo | `CAMBRA_DISCOVERY_IMPLEMENTATION.md` |
| Copia, bloque 07 | 1.544 lugares, 35 colecciones | registro acumulado |
| Copia, bloque 14 | 1.589 fichas, 1.588 activas, 1.585 recomendables; 29 fichas de otro tipo (23 eventos, 4 experiencias, 2 comunidades) | registro acumulado |

Las colecciones están muy desiguales (MEDIDO): 1.585 en la general, 731 en mesas, 226 en bares, 112 en café y 110 en panaderías; cuatro colecciones tienen **un solo lugar** (`lunch-break`, `paris-classics`, `plant-based`, `tasting-menus`) y tres tienen dos.

## 7. Rendimiento (COMUNICADO salvo indicación)

| Medida | Antes | Después | Bloque |
|---|---|---|---|
| Feed | 5.198 ms | 3.901 / 3.558 ms | 54 |
| YOU | 1.471 ms | 983 ms | 54 |
| Access | 1.855 ms | 620 ms | 54 |
| Lecturas de datos | 19 | 10 | 54 |
| Lecturas de datos (ARCHIVADO, datos simulados, 1.601 lugares) | 10 | 7 | 55 |
| Comprobaciones de identidad editorial | 960.000 | 3.200 | 54 |

El objetivo «siempre menos de 1 segundo» **no se cumple** en la primera carga.

## 8. Errores reales encontrados y corregidos (COMUNICADO)

- Historia tapada por la foto.
- Bucle en el alta de socios comerciales.
- Choque de 20,75 px en la cabecera a 320 px de ancho.
- Logotipo crema sobre blanco.
- Un filtro devolvía **cero lugares** en el servicio real aunque las pruebas pasaban (bloque 27).
- El servidor de vista previa servía código viejo: lista de espera (bloque 40), listas públicas (51–52). Se arregló con paquetes autocontenidos.

Lección general del proyecto: **«pruebas en verde» no garantizó que el servidor ejecutara ese código.** Ocurrió varias veces.

## 9. Lo que falta o salió mal

1. Nunca publicado. Sin pagos reales: el cobro responde 409 a propósito.
2. Cero socios comerciales firmados e inventario vacío. Los hoteles citados son objetivos.
3. Faltan fotos reales de los lugares: dependen de claves y presupuesto de Google del titular.
4. Uso real mínimo: 1 cuenta, 1 inscripción en lista de espera, 0 seguidores, 0 listas propias, 3 «quiero ir».
5. Sin segunda cuenta de prueba: alta por código, seguimiento mutuo y denegación de administración no se han probado de verdad. Apple tampoco.
6. Cámara, micrófono, galería y gestos sin probar en un teléfono. No hay binarios de iOS ni Android.
7. Los archivos de asociación con las apps se sirven con identificadores de relleno.
8. Borrado de cuentas: procedimiento escrito, **nunca ejecutado**. Los «Moments» de 24 h se ocultan, no se borran.
9. No hay programador de tareas para limpiezas y repeticiones.
10. Pendientes legales: base y plazos de conservación, contrato con la plataforma, entidad de alojamiento, cláusula de entrenamiento, edad mínima, teléfono profesional y director de publicación.
11. Los hashes de contactos para «encontrar amigos» se podrían adivinar por enumeración.

### Aviso de seguridad (hereda del traspaso del 27 de septiembre)
`CAMBRA_DISCOVERY_HANDOFF.md`, sección 24, dice que tres claves se pegaron en un chat (Google, Open Places y Powens de pruebas) y **recomienda rotarlas**. No he encontrado constancia de que se hiciera. No contiene los valores y no los he buscado.

## 10. Vídeo de marca

`V/outputs/CAMBRA-sting-16x9.mp4` y `CAMBRA-sting-9x16.mp4`: 6 segundos, 180 fotogramas a 30 por segundo. El monograma se dibuja, se convierte en la palabra CAMBRA y el fondo pasa de verde a crema. Terminado.

## 11. No leído y por qué

| Qué | Motivo |
|---|---|
| Copias antiguas de `CAMBRA_CITY_CLUB_WORK.md` y `AGENTS.md` | Sustituidas por la última. De la última `AGENTS.md` (61 KB) solo el final |
| `BLOCK28_WORKLOG_APPEND` y anexo 28/29 completo | Mismo contenido en el registro acumulado (el anexo, primeros 5 KB) |
| 676 `.mjs`, 513 `.jsx`, 338 `.js`, 254 `.css` | Código: solo propósito |
| JSON de verificación de cada bloque, salvo 55, 56 y 57 | Volumen; las cifras salen de los informes |
| Paquetes `.b64`, `.bundle` y `integration*.json` | Transporte de código, sin texto propio |
| Unas 490 imágenes PNG, incluidas las capturas | No se han mirado visualmente |
| `outputs/cambra-fotografias.html` | Solo la cabecera y las cinco primeras de 36 fichas |
| `work/positioning-print-preview.pdf` | Impresión del plan de posicionamiento ya leído en HTML |
| Registros de pruebas | Solo el resumen y los fallos del bloque 55 |
| Documento fiscal | Mirado por encima para identificarlo; contenido no copiado |
| ffmpeg en `V/work/vendor` | De terceros |
| El Word de diseño y los Excel de inventario citados en el registro | No están en esta zona |
