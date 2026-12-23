# Informe: carpeta del 29 de octubre de 2026, "…this-is-an-4", mitad 2

Carpeta leída: `/Users/xavimartinezcontero/Documents/Codex/2026-10-29/referenced-chatgpt-conversation-this-is-an-4` (abajo, `B/`). Solo lectura; no se ha tocado ni ejecutado nada de ella.

## En una frase
No es investigación: es una **biblioteca de guiones de cine para estudio personal**. Para WeightLab, Interacciones, OLFUCKTORY, CAMBRA, AQUA, TRACE o la IAG no aporta nada: ni NUEVO, ni YA ESTÁ, ni CONTRADICE. Buscados esos nombres en los scripts, índices, textos y fuentes de la carpeta: cero apariciones.

La mitad 1 (`agentes/codex_oct29_4a/INFORME.md`) ya da el inventario, las áreas y las 15 prioritarias. Aquí va lo que añado: si cada archivo es de verdad la película que dice, y sus defectos.

## Etiquetas
**medido** = recalculado hoy sobre los archivos. **solo comunicado** = lo dice un documento y no lo he comprobado. **demostrado** = no se aplica; no hay hipótesis que probar.

## Mi parte
| Dato | Valor (medido) |
|---|---|
| Archivos totales de la carpeta | 1.135 |
| Documentos de mi mitad (líneas pares) | 463: 238 PDF, 214 HTML, 11 TXT; 390 contenidos distintos |
| De ellos, guiones de la entrega final | 154 |
| Redactados para el usuario o por él | `Continuacion_191_300.txt` (y su copia en `work/sources/`) y `Guiones_descargados.txt` |
| El resto | guiones y páginas web de terceros guardadas |

## Comprobaciones
| Cifra | Resultado | Etiqueta | Archivo |
|---|---|---|---|
| Guiones descargados | 308 (252 PDF, 56 HTML/TXT) | medido | `B/outputs/biblioteca_guiones/Indice_maestro.csv` |
| Huella SHA-256 igual en archivo, índice y manifiesto | 308 de 308 | medido | `…/Manifiesto_archivos.csv` |
| Páginas de los PDF | 29.982; coincide en 252 de 252 | medido | `…/Indice_maestro.csv` |
| **El archivo corresponde a la película indicada** | 308 de 308: 261 por el título al principio del texto, 20 leyendo el comienzo o la portada, 27 mirando la portada o primera página escaneada | medido | `…/Guiones/` |
| Lista 191–300 | 110 títulos, numeración completa | medido | `…/Fuentes_originales/Continuacion_191_300.txt` |
| Libro Excel: 0 diferencias de fórmula y 0 errores | no reabierto | solo comunicado | `B/work/workbook_qa/summary.json` |

La fila de identidad es nueva: la mitad 1 la dejó sin comprobar. Prueba que cada archivo es de esa película; **no** prueba que esté completo ni que la fecha de borrador del índice sea exacta.

Cobertura por época (medido, guiones / películas del índice):

| Época | Con guion | Total |
|---|---|---|
| Antes de 1970 | 30 | 74 |
| 1970–1999 | 79 | 119 |
| 2000–2019 | 82 | 120 |
| 2020 en adelante | 117 | 123 |

La cobertura es casi completa desde 2020 y baja antes de 1970: 30 de 74.

## Lo desfavorable
1. **The Long Goodbye (F172) está incompleto y el índice no lo avisa.** La portada lleva escrito "Missing page 21" y el PDF salta de la página 20 a la 22 (visto). Además, la columna Versión dice "march 7, 1982" y la portada dice 7 de marzo de **1972**. `Duplicados_y_correcciones.csv` detectó la fecha rara, pero no corrigió la columna ni menciona la página.
2. **28 PDF no permiten buscar texto, no 27.** A los 27 escaneados se suma Challengers (F301): se ve bien, pero al extraer el texto salen símbolos. El índice sí lo avisa en Versión; el recuento de la mitad 1 no lo incluye porque tiene muchos caracteres, aunque ilegibles.
3. **12 Angry Men (F010) y otros escaneos con texto automático** (F175, F280, F297, F371, F383, F389, F409) salen con muchas letras equivocadas. Buscar una frase en ellos puede fallar aunque esté.
4. **Traducciones sin señalar en Versión.** L'Avventura (F113, trad. Louis Brigante), Viridiana (F138, trad. Piergiuseppe Bozzetti) y La pasión de Juana de Arco (F149, trad. Oliver Stallybrass) son traducciones inglesas firmadas, no el texto original. El índice solo dice "consultar cabecera". Importa si se quiere estudiar el diálogo.
5. **The Passenger (F117) es un libro publicado**, con fotografías, escaneado entero. El índice lo dice. Es el caso más claro de no redistribuir.
6. **The Silence of the Lambs (F016)** está en codificación UTF-16. Un programa que lo lea como texto normal cuenta mal (me pasó: 135.310 "palabras" en vez de 31.112). No está dañado.

## Una sospecha mía que no se sostuvo
Rebecca (F157) parecía una copia posterior al rodaje: portada de marzo de 1940, créditos y reparto completos, y la primera página solo con voz. Miré las páginas 50, 120 y 173: tienen escenas numeradas y hojas de cambios de 1939. Es material de producción; se queda como está.

## Archivos sobrantes en `work/` de mi mitad
Cinco PDF descargados que no están en la entrega:

| Archivo | Motivo |
|---|---|
| `B/work/new100/downloads/N104.pdf` | The Curious Case of Benjamin Button, 199 páginas, 2006. Guion válido; `new100/integrate.py` lo excluye para dejar justo 100. **Se puede añadir sin buscar nada.** |
| `B/work/selling/F168.pdf` | The Manchurian Candidate, versión de 2004, no la de 1962 pedida |
| `B/work/slug/downloads/F178.pdf` | The Shining, texto de posproducción |
| `B/work/slug/downloads/F192.pdf` | Memories of Murder, traducción parcial no autorizada |
| `B/work/slug/downloads/F265.pdf` | Eyes Wide Shut, copia que reproduce el montaje; se usó otra de 98 páginas |

Los motivos de los cuatro últimos son **solo comunicados** (`…/Revision_fuentes_adicionales.csv`). El de Benjamin Button es mi lectura del script, que no explica la razón.

## Pendiente
- Siguen sin archivo 128 películas; 14 son de las 15 prioritarias.
- Con vía de acceso ya localizada (solo comunicado, `…/Prioridad_15_peliculas.csv`): Bad Education (préstamo digital de 21 días), The Skin I Live In (edición de Anagrama), The Servant (acceso universitario), The Piano Teacher (Cahiers du cinéma), The Cook, the Thief… (Dis Voir) e In the Mood for Love (edición digital francesa, 3,99 € en octubre).
- Reintentar Oldboy y The Watermelon Woman: fallaron por límite de peticiones (error 429), no porque falte el archivo.
- Corregir la ficha de F172 y buscar su página 21.
- Reconocimiento de texto en los 28 PDF, si se quiere buscar dentro.

## Leído y no leído
| Material | Lectura |
|---|---|
| `LEEME.txt`, `Markdown pegado(3).md`, `Continuacion_191_300.txt`, `Duplicados_y_correcciones.csv`, `Ampliacion_Cinephilia.csv`, `Control_cobertura.json`, `package_qa.json`, `summary.json`, `attempt_log.json`, `directors.txt` | enteros |
| `Prioridad_15_peliculas.csv`, `Revision_fuentes_adicionales.csv` | todas las filas; en la primera, columnas principales |
| `Guiones_descargados.txt` | el principio; repite el índice |
| `Indice_maestro.csv`, `Manifiesto_archivos.csv` | por programa |
| `package_library.py`, `new100/choose.py`, `new100/integrate.py` | enteros; `consolidate.py`, el principio; los demás scripts, no |
| Guiones | **no leídos como obras**: solo portada, comienzo, final, huella, páginas y algunas páginas sueltas |
| Páginas HTML guardadas en `work/` (sitios de guiones y prensa) | **no leídas**: descargas de terceros |
| Los 10 ZIP, imágenes, `Indice_maestro.xlsx` y JSON grandes de búsqueda | no revisados por mí; los ZIP los comparó la mitad 1 |
