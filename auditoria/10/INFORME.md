# Auditoría 10: Cognition Zero H65, H66 y H74

23/12/2026. Criterio en `CRITERIO.txt`. Escribí dos añadidos después de ver ensayos previos y ahí consta. Todo lo original queda intacto.

## Veredicto

Los dos informes de `agentes/` son fiables: sus tablas salen de sus datos. Encontré una conclusión equivocada (el aprendizaje activo), una extrapolación mala y una cifra que no se puede medir con ese reloj. La idea de H65 queda más firme que antes. De mis tres intentos de mejora de H70, H71 y H72, uno funciona a medias y dos no dan ventaja.

## Fallos

**Medio**

1. **El aprendizaje activo no ahorra lecturas frente a la búsqueda directa.** `cz_h74/INFORME.md` dice que «ahorra lecturas en los mundos del autor». Solo es cierto frente al cociente completo. Con sus mismas semillas lee menos que la BFS en **1 de 30** mapas y en **0 de 30** rejillas. Las medianas son 448 frente a 118 y 652 frente a 146. En mapas la media engaña (501 frente a 654) porque unos pocos mundos con metas imposibles obligan a la BFS a leerlo casi todo: hasta 15.600. (`activo_por_mundo.txt`)
2. **Fallo de programa en ese mismo método.** En `transfer_y_lstar.py`, función `G`, `if p is None:break` da por bueno que el modelo diga «no hay camino», sin comprobarlo. De ahí sale el 2,5 % de aciertos en la rejilla grande.
3. **La BFS con 200.000 consultas estaba extrapolada desde 1.000** (`rival_cociente.cpp`, línea 50). Medida entera cuesta entre **2,7 y 8,2 veces** más que esa recta. Con 20.000 consultas, entre 1,0 y 3,4 veces. El informe avisaba de la extrapolación, pero no de su tamaño. Los veredictos casi no cambian: con 200.000 el cociente del autor pasa de 8 empates a 7 empates y 1 victoria. (`compara_bfs.txt`, `detalles.txt`)

**Leve**

4. **H66-B con 7 elementos, tramo final:** el 16,57 % son 0,059 µs, o sea **1,4 pasos del reloj** de este Mac. No sirve como cifra. Con 8 y 9 elementos son 13,5 y 115 pasos: esas sí valen. El informe de H74 avisa de este problema y el de H65/H66 no.
5. **El «17,8 veces» de la bidireccional en mapas** es un cociente de sumas con intervalo ancho: [11,1, 31,7]. En rejilla 5×5 es 7,2 [4,9, 11,3] y en 7×7 es 3,3 [2,5, 4,0]. La conclusión se mantiene.
6. **Los mundos de H70 apenas repiten nada:** de 50 tareas se repiten entre 0,2 y 1,2 metas y entre 0 y 0,6 salidas. No sirven para juzgar si recordar ayuda, ni a favor ni en contra.

## Comprobado y correcto

- `RESULTADOS.txt` y `salida_resto.txt` se regeneran idénticos.
- La tabla del cociente mal atribuido (60,32 % publicado, 21,16 % en su CSV) es correcta. También el «12,6 a 59 veces» del modo 6 frente a la BFS.
- `reward_results.json` sale byte a byte. En H65 repetí 3 mundos de 7 elementos: 18 de 18 filas iguales. `verificar.py` pasa entero.
- Grupos raros: 274 mundos, 7 familias, 0 fallos. Las calibraciones de H65 caen dentro de la rejilla, no en el borde.
- La amortización del cociente (840–7.700 consultas) da 950–9.100 con la BFS medida entera. Mismo orden.

## Mejoras medidas

**1. Prueba que faltaba en H65: de dónde sale el ahorro.** 40 mundos nuevos por tamaño y dos generadores de azar. Ahorro total de operaciones frente al índice fijo:

| Elementos | Guardar solo la ruta resuelta | Guardar todas las ramas | Ramas, con otro generador |
|---|---:|---:|---:|
| 7 | 3,3 % [2,0, 4,8] | 18,9 % [15,7, 22,5] | 17,6 % [14,5, 20,9] |
| 8 | 2,4 % [1,6, 3,2] | 26,9 % [22,8, 32,4] | 21,8 % [19,3, 24,2] |
| 9 | 0,4 % [0,2, 0,6] | 24,9 % [23,0, 26,8] | 24,2 % [22,1, 26,4] |

El valor está en guardar lo explorado, no la respuesta. Y no depende del generador del autor, duda que el informe dejaba abierta. En las 11 últimas tareas solo hay ventaja clara con 8 elementos, igual que decía el informe.

**2. Cociente tolerante para H71: a medias.** Una clase solo se parte si cada trozo reúne al menos 4 estados. Tras cada paso se mira dónde se ha caído, y si falla se busca de verdad.

| Mundo | Daño | Clases, exacto | Clases, tolerante | Resueltas sin BFS | Óptimas |
|---|---|---:|---:|---:|---:|
| Mapa ×64 (12 mundos) | 1 transición | 1.024 | **16** | 100 % | 100 % |
| Rejilla 5×5 ×64 (8) | 1 transición | 1.600 | **25** | 100 % | 100 % |
| Rejilla 15×15 ×16 (3) | 1 transición | 3.600 | 467 | 100 % | 95,3 % |
| Mapa ×64 | 5 % | 1.024 | 76 | 100 % | 96,5 % |
| Rejilla 15×15 ×16 | 5 % | 3.600 | 304 | 56 % | 61,3 % |

- Las clases son medianas. En la rejilla 5×5 con una transición cambiada hubo un mundo que se fue a 148.
- Arregla casi siempre la fragilidad ante una excepción suelta. Con daño del 1 % o más crea clases de ruido, y en la rejilla grande planifica mal.
- **No ahorra tiempo.** En los mundos pequeños preparar cuesta 14–146 ms y la BFS resuelve las 50 tareas en 0,2–6,5 ms. Solo ahorra tamaño, y pierde el certificado.
- El 100 % de tareas resueltas se debe en parte al rescate con BFS.

**3. Elegir ese mínimo por longitud de descripción: no pasa mi criterio.** Recupera las 16 y 25 clases justas con daño del 1 al 10 %, y lo no explicado baja entre 14 y 33 puntos. Pero no mejora los planes: con daño del 10 % pierde 2 puntos de óptimas. En la rejilla 15×15 **se hunde a 3 clases y resuelve el 0 % sin BFS**, incluso sin daño: explica el 99,1 % de las transiciones y borra lo que hace falta para llegar a la meta.

**4. Aprendizaje activo corregido.** En la rejilla grande (8 mundos) pasa del 2,0 % al **100 %** de tareas resueltas, el 90 % óptimas. El precio es leer 14.081 transiciones, lo mismo que la BFS (14.076). Queda corregido, pero sin ventaja. En mapas sube de 501 a 1.007 lecturas.

**5. A\* contra la bidireccional en H70: pierde.** Las longitudes coinciden tarea a tarea. Tarda más en mapas (−217 %) y reinicio (−244 %). En rejilla 5×5 el intervalo toca el cero. La bidireccional sigue siendo el rival a batir.

## Texto que conviene corregir

- `cz_h74/INFORME.md`, aprendizaje activo: «lee mucho menos que el cociente completo, pero más que la BFS directa en 59 de 60 mundos».
- `cz_h65_h66/INFORME.md`, H66-B con 7 elementos: «en el tramo final la diferencia es de un paso de reloj; no concluyente».

## Para PHI CORE

**Ayuda**
- Guardar todo lo recorrido al resolver, no solo el plan (18–27 % menos de operaciones). Solo está probado con acciones reversibles y exactas.
- Un «no hay camino» del modelo es una hipótesis. Hay que comprobarlo antes de rendirse.
- No partir un estado por una sola excepción. Exigir apoyo mínimo y anotar la excepción aparte.
- **Cuidado con elegir leyes solo por bits.** La ley más corta puede predecir el 99 % y no servir para actuar. Conviene probar también si con ella se alcanzan metas.
- Tener la BFS directa y la bidireccional como rivales obligados de `planifica.py`.

**No ayuda**
- El cociente exacto en mundos con ruido, el selector por recompensa de H66-A y el certificado de H66-A como idea propia.
- Nada de esto prueba inteligencia general: son mundos pequeños, con las tablas dadas.

## Sin mirar

- H66-B (C++) no lo compilé ni repetí: solo recalculé desde sus datos. Tampoco repetí H67, H68 ni los datos reales de H72.
- H65 publicado con 8 y 9 elementos: comprobé sus archivos, no lo volví a ejecutar.
- La rejilla 15×15 no entró en la repetición de la BFS sin extrapolar.
- Novedad en la literatura, memoria y energía.
- No probé ninguna idea dentro de PHI CORE; no abrí su examen (`universos`).
- La máquina iba con carga 50–85: los tiempos son orientativos, los recuentos no.
- Pocas semillas en la rejilla 15×15: 3, 4 y 8 mundos según la prueba.

## Reproducir

Cada programa lleva su uso en la primera línea; `CARPETA_H74` es el ZIP descomprimido. Las salidas están en los `.txt` del mismo nombre. El C++ se compila con `clang++ -O2 -std=c++17 -I CARPETA_H74`. `cociente_excepciones` es el ensayo previo con 2 semillas que llevó al tolerante. `bfs_medida.csv.gz` son las medidas nuevas de la BFS.
