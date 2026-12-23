# Auditoría 15: IAG_TODO_LO_UTIL.md e INVENTARIO_MATEMATICAS.md

## Veredicto
**Las cifras están bien copiadas y las que he recalculado salen.** No he encontrado ningún número inventado. Fallan una conclusión (H90), lo que se da por perdido y varias frases a las que les falta la condición o el rival. Hay copias corregidas de los dos documentos; los originales no se han tocado.

## Fallos

**Graves**
1. **Se da por perdido lo que ya tenemos.** `IAG_TODO_LO_UTIL.md:182` dice que faltan los originales de XV, XX, XLIV, LI, LVIII y LIX. Están en `CAMBRA_CODIGO_E_INFORMES_PARA_CLAUDE_2026-12-23.zip` (Descargas), dentro de `Interacciones_LIX.zip`. También están X a XIX, XXIII y XXIV, que la matriz da por ausentes o solo mencionadas. Todas las copias tienen la huella correcta; faltan algunos registros y datos grandes. Solo siguen sin aparecer XXXIII, XLIII y el código de LV. (`busca_originales.py`)
2. **«Con 16 pruebas al azar por acción no falló ninguno» (línea 46) es falso para una acción.** Contaba cuatro acciones defectuosas por mundo y bastaba cazar una. Con una sola se escapa el 22,6 % (medido por la auditoría 11; yo solo he hecho la cuenta). Esa excepción afecta a 1 de cada 16 estados: 16 lecturas la dejan pasar el 35,6 % de las veces y hacen falta 47 para bajar del 5 %. Lo contradice la regla 3/p de la línea 33 del mismo documento.

**Medios**
3. **`INVENTARIO:88`: «445 de 450 y cinco abstenciones no aparece».** Sí aparece, en `INICIO.md` de LIX. Recontado en su `extra.csv`: 445 resueltos, 5 abstenciones, 0 falsos. Es un arreglo hecho después de ver los fallos y sobre los mismos casos (antes, 438): no confirma nada. (`lix_li.py`)
4. **Línea 111, Interacciones:** calla que BM25 con dos documentos es más barato (el nuestro cuesta un 40 % más) y que no se cumplió el criterio previo. Lo dice `agentes/coste_total/INFORME.md`.
5. **Línea 44:** contrapone el 83 % al 79,6 % «frente a leerlo todo». Los dos son frente a leerlo todo.
6. **Líneas 120-122, WL28:** los seis idiomas son los de la calibración, y el ahorro es un 0,8 % del modelo. «Sirve para que quepa» no se aplica a esos 37 MB.
7. **La marca (R) promete de más.** En las líneas 43, 45, 54, 57 y 58, cifras clave son del propio refutador y nadie intentó tumbarlas aparte. En la 46, solo se revisó el mínimo n².
8. **Línea 128, Q22:** falta que falla el 17 % de las tareas con un 1 % de respuestas erróneas (auditoría 05). **Línea 129:** «1 de cada 500» exige que la ley falsa falle en el 60 % de los casos o más.
9. **Desfasado:** automejora «sin construir» (ya hay máquina en prácticas), y no cita `phi_core/` ni la demostración de ventanas.

**Leves**
- Línea 130: 12 preguntas donde bastan 7.
- Línea 85: da 579 el Gauss de Jordan con seis órdenes; el de dos pasadas da 585. El 0 % solo vale con 3 bits (auditoría 06).
- Línea 55: calla que las rutas de H65 son más largas; la ventaja se pierde si cada una se ejecuta entre 3 y 11 veces.
- Línea 180: tampoco se revisaron H70 ni H100.
- Inventario: no dice que «fila» es la de la hoja de cálculo con la cabecera como 1. Contadas así, las ocho son correctas.
- Inventario, 1/(f+1): falta que como constante exacta no vale en general.

## Comprobado con programa propio (`recalcula.py`; LI en `lix_li.py`)

| Afirmación | Resultado |
|---|---|
| Dos estímulos separan las 2.632 leyes | 2.632 firmas distintas |
| 26 − 2√57 | Sale; añado una prueba corta de la cota |
| Fórmula de ventanas (regla de la derecha) | 80 casos hasta n = 12, 0 fallos |
| P + Σ⌈L/B⌉ | 1.016 casos pequeños, 0 fallos (con el certificado ya reducido a pruebas útiles) |
| Tamaños de grupo; 28,4 %, 92,69 %, 3,74 %, 13 %; 299 / 2.995 / 29.956 | Todos bien |
| 781 de 810, 0 de 810 y 0 de 540 | Recontados desde los datos: iguales |
| H65: 21-29 %, 120 de 120 mundos | Recontado: igual |
| LI: 227 fallos en 429 paradas | Suman desde su tabla original, que se daba por perdida |
| Las 70 fórmulas | Clasificadas todas, una vez cada una |

## Mejoras medidas

| Qué | Antes | Después |
|---|---|---|
| H140: 179 y 236 venían de redes distintas | 179,4 y 235,7 en dos lotes | **Mismas 200 redes: 179,3 y 235,7**, un 24 % menos; diferencia [−57,5; −55,4] |
| Reparar una ley de 64 coeficientes | 12 preguntas | **7, el mínimo posible.** Corrigen 64 de 64 cambios sueltos y detectan 2.016 de 2.016 dobles. Tres cambios sí engañan: para eso eran las otras 5 |
| Versiones de Interacciones sin original | las 6 de la línea 182 | 0 de esas 6 |
| Lista de 20 defectos (`controla.py`) | 20 | 0, y 0 enlaces rotos |

La última fila es un control de edición: escribí la lista después de encontrar los defectos.

## Qué sobra
La línea 88 (H118 V2, velocidad en dos equipos) y los apartados de revisión humana y WeightLab no ayudan a la IAG. Los he dejado: quitarlos es decisión de Xavi.

## Para PHI CORE
- **Ayuda:** decir siempre cuántas comprobaciones hacen falta **por pieza** (3/p), no por mundo; elegir qué mirar entre lo que ya hay que leer; reparar con 7 preguntas en leyes lineales sin ruido; memoria que propone y prueba aparte que acepta, con la versión que aguanta ruido.
- **No ayuda:** los porcentajes frente a leerlo todo, WL28 ni la fórmula de ventanas (dice cuánto se lee de más, no cómo descubrir leyes).
- **Sigue siendo el hueco:** crear piezas que nadie le dio.

## Lo que falta
- **Auditar los originales aparecidos** (X a XX, XXIII, XXIV, LI, LVIII, LIX). Solo he comprobado huellas y recontado dos tablas. La matriz sigue dándolos por ausentes.
- No he encontrado la cifra 66,61 % de Compute en los 598 textos del ZIP.
- Solo contrastado con su informe, sin recalcular: H66, H71, H74, H80-H82, H98, H99, H110, H115, H116, H118, H120, H130, coste_total (salvo leer su JSON), revisión humana, WL28 y el examen del agente.
- No contrastados con su fuente: el apartado 7 del inventario (no abrí `DEMOSTRACIONES.md`), los porcentajes de PHI-68, y las 27 y 78 lecturas más allá de la matriz.
- No he buscado antecedentes: sin red.
- **Dos descuidos míos.** Lancé un `find` de dos niveles en OneDrive, se colgó y lo paré; no abrió nada. Y dos búsquedas de texto recorrieron también los `.md` de `phi_core/universos`; no mostraron nada de allí.

## Archivos
`IAG_TODO_LO_UTIL_corregido.md`, `INVENTARIO_MATEMATICAS_corregido.md`, `corrige.py` (los 31 cambios), `controla.py`, `recalcula.py`, `busca_originales.py`, `lix_li.py`, `h140_mismas_redes.py` (necesita las salidas de `agentes/cz_refutar/t2.py` con semillas 50000 a 50199, de 50 en 50) y sus `salida_*.txt`.
