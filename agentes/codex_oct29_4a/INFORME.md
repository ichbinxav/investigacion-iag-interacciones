# Informe: carpeta del 29 de octubre de 2026, "…this-is-an-4", mitad 1

Carpeta leída: `/Users/xavimartinezcontero/Documents/Codex/2026-10-29/referenced-chatgpt-conversation-this-is-an-4` (abajo, `B/`). Solo lectura; no se ha tocado nada.

## En una frase
No es investigación: es una **biblioteca de guiones de cine para estudio personal**. No aparece OLFUCKTORY, CAMBRA ni WeightLab en sus textos, tablas, JSON ni código propio (búsqueda por palabra). Para WeightLab e Interacciones no hay nada NUEVO, ni YA ESTÁ, ni CONTRADICE.

## Etiquetas
- **medido**: lo he recalculado hoy sobre los archivos.
- **solo comunicado**: lo dice un documento de la carpeta y no lo he comprobado.
- **demostrado**: no se aplica; aquí no hay ninguna hipótesis que probar.

## Qué hay

| Ruta | Qué es |
|---|---|
| `B/outputs/biblioteca_guiones/` | Entrega final: LEEME, índices, controles y 308 guiones en 6 áreas |
| `B/outputs/*.zip` | 10 ZIP: el final (308 guiones) y 9 anteriores o parciales |
| `B/outputs/Dangerous_Liaisons_1988_guion_103_paginas.pdf` | Copia suelta de un guion que también está en la biblioteca |
| `B/work/` | Scripts de búsqueda, descarga y montaje; páginas web guardadas; controles |
| `B/daily/` | Vacía |

Inventario (medido): 1.135 archivos, 3.096.540.432 bytes; 850 contenidos distintos por SHA-256 (2.758.719.514 bytes). De ellos, 927 son .md/.txt/.docx/.pdf/.html; casi todos son guiones o páginas web de terceros.

## Cifras

| Cifra | Valor | Etiqueta | Archivo |
|---|---|---|---|
| Películas únicas en el índice | 436 | medido | `B/outputs/biblioteca_guiones/Indice_maestro.csv` |
| Guiones descargados | 308 (252 PDF, 46 HTML, 10 TXT) | medido | `…/Manifiesto_archivos.csv` y `…/Guiones/` |
| Sin guion | 128 (97 no localizados, 28 edición o archivo, 3 de terceros con permiso sin verificar) | medido | `…/Indice_maestro.csv` |
| Tamaño y SHA-256 frente al manifiesto | 308 de 308 coinciden; 0 repetidos | medido | `…/Manifiesto_archivos.csv` |
| Páginas de los 252 PDF | 29.982; coincide PDF a PDF | medido | igual |
| Referencias recibidas | 452 filas = 190 + 110 + 50 + 100 + 1, más una fila vacía | medido | `…/Cobertura_todas_las_entradas.csv` |
| Referencias repetidas unificadas | 15 | contadas en el listado | `…/Duplicados_y_correcciones.csv` |
| Los 50 PDF de la selección anterior siguen dentro | 50 de 50 por huella | medido | `…/Fuentes_originales/Catalogo_50_anterior.json` |
| ZIP final | íntegro; huella igual a la anotada; mismo contenido que la carpeta | medido | `B/work/package_qa.json` |

Crecimiento de la biblioteca (medido contando dentro de los ZIP): 62 → 133 → 191 → 204 → 304 → 306 → 307 → 308.

Guiones descargados por área / películas del área (medido):

| Área | Con guion | Total |
|---|---|---|
| 01 Queer, deseo, identidad | 55 | 79 |
| 02 Poder, clase, sátira | 61 | 81 |
| 03 Thriller, crimen, psicología | 103 | 137 |
| 04 Autor europeo, forma visual | 13 | 45 |
| 05 Drama, personajes, adaptación | 75 | 93 |
| 06 Musical, melodrama visual | 1 | 1 |

El hueco grande es el cine de autor europeo: 13 de 45.

## Las 15 prioritarias
Archivo: `…/Prioridad_15_peliculas.csv`. Elegidas, según el LEEME, por afinidad con el cine del usuario. Solo una tiene guion.

| Orden | Película | Estado |
|---|---|---|
| 1 | The Handmaiden (2016) | no localizado |
| 2 | The Servant (1963) | biblioteca digital con acceso |
| 3 | Dangerous Liaisons (1988) | **descargado**, 103 páginas escaneadas |
| 4 | Portrait of a Lady on Fire (2019) | edición publicada |
| 5 | The Law of Desire (1987) | sin descarga autorizada |
| 6 | Stranger by the Lake (2013) | sin descarga autorizada |
| 7 | The Piano Teacher (2001) | edición publicada |
| 8 | The Cook, the Thief, His Wife & Her Lover (1989) | edición publicada |
| 9 | Festen (1998) | no localizado |
| 10 | The Exterminating Angel (1962) | no localizado |
| 11 | Bad Education (2004) | biblioteca digital con acceso |
| 12 | The Skin I Live In (2011) | edición autorizada |
| 13 | Laurence Anyways (2012) | sin descarga autorizada |
| 14 | In the Mood for Love (2000) | edición digital de pago |
| 15 | Happy Together (1997) | sin descarga autorizada |

## Lo desfavorable
1. **27 de los 252 PDF no tienen texto útil** (medido con pdftotext, menos de 200 caracteres por página): F020, F021, F027, F091, F095, F096, F117, F153, F154, F157, F158, F159, F165, F172, F174, F176, F240, F250, F259, F261, F262, F266, F282, F287, F291, F293, F436. Para buscar en ellos haría falta reconocimiento de texto. El LEEME solo dice "algunos". Otros tienen texto con errores de reconocimiento (se ve en el campo Versión de F348, F371, F412, entre otros).
2. **La auditoría independiente es de una versión vieja.** `B/work/independent_qa.json` aprueba 21 controles, pero sobre 335 películas y 62 guiones (11:32 UTC). No cubre los 246 guiones posteriores. Mis comprobaciones cubren existencia, tamaño, huella y páginas de los 308, no que cada texto sea la versión que dice el índice.
3. **Derechos.** El LEEME avisa de que muchos archivos vienen de repositorios públicos y no hay autorización individual documentada: vale para estudio, no para redistribuir.
4. **Casablanca (F003)** empieza con ficha de la película estrenada, duración incluida, y un comentario sobre el rodaje. Es una copia preparada después del estreno, no un documento original de producción. No he comprobado si el resto es guion o transcripción.
5. **El LEEME se contradice en un punto:** presenta la lista de 15 como "películas pendientes", pero una ya está descargada (lo aclara más arriba). También llama "incluido" a Portrait of a Lady on Fire, que solo tiene ficha y enlace.
6. **15 intentos no incorporados** en `…/Revision_fuentes_adicionales.csv`: remakes, continuidades, traducción parcial, texto teatral, fichas sin PDF y tres errores 429. A Single Man se recuperó después.

## Espacio en disco
Los 10 ZIP ocupan 2.254.016.716 bytes. He comparado por huella todos los guiones de los 10 ZIP: **ninguno falta en la carpeta final**. Los 9 que no son el final suman 1.881.931.104 bytes (unos 1,88 GB). Se podrían retirar sin perder guiones, si el usuario lo decide; no he comparado sus índices antiguos. No he borrado nada. Al terminar, el disco marcaba unos 196 MB libres.

## Qué se puede reutilizar
- El método de catálogo: conservar el título literal recibido, separar remakes, fila vacía aparte, huella por archivo y estado claro de "sin archivo". Está en `B/work/consolidate.py` y `B/work/package_library.py`.
- `consolidate.py` y `independent_qa.py` leen la carpeta hermana `…-this-is-an-3/outputs/50_guiones_cine_de_autor`. Si se mueve o borra, no se podrán volver a ejecutar tal cual.

## Leído y no leído

| Material | Lectura |
|---|---|
| `LEEME.txt`, `Markdown pegado(3).md`, `B/work/new100/directors.txt` | enteros |
| `Control_cobertura.json`, `package_qa.json`, `workbook_qa/summary.json`, `qa_1_100.json`, `qa_101_190.json`, `attempt_log.json` | enteros |
| `Prioridad_15`, `Duplicados_y_correcciones`, `Revision_fuentes_adicionales` | columnas principales de todas las filas; algunos textos cortados |
| `Indice_maestro.csv`, manifiesto, cobertura | por programa, más muestras |
| `Continuacion_191_300.txt` | solo el principio (línea par: toca a la mitad 2) |
| Scripts de `work/` | seis, por partes; del resto solo nombre y tamaño |
| Los guiones (308 y sus copias) | **no leídos**: obras de terceros; solo huella, páginas y presencia de texto |
| Páginas HTML guardadas en `work/` | **no leídas**: descargas de terceros |
| `Indice_maestro.xlsx` | solo nombres de hojas y número de filas |
| Imágenes y JSON grandes de búsqueda | no revisados |
