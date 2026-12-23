# Refutación B3: resultados 35 a 39

Repasé las demostraciones a mano y escribí programas propios (`refuta_B3_35.py`, `35b`, `36`, `37`, `38`, `39`). También repetí parte de los programas de los autores. **Ningún teorema ha caído.** Han caído una conjetura (38), una comparación con rival flojo (35) y varias pretensiones de novedad.

| n | aguanta | novedad | utilidad |
|---|---|---|---|
| 35 | corregido | variante | probar |
| 36 | sí | variante | no aporta (hoy) |
| 37 | sí | variante | probar |
| 38 | corregido | variante | probar |
| 39 | corregido | variante | probar |

## 35. Error fértil
- **Pruebas:** correctas. T1 es reordenación y T2 es contar una fila: ciertos, casi triviales. T4, calculado de forma exacta para N=8, 20 y 40, queda muy por debajo de su cota.
- **Cifras propias (200 mundos), acierto / información:** "y" 50 % N=60, 0,18 / 0,86; "y" 30 % N=120, 0,00 / 0,93; "o exclusivo" 50 %, 0 / 0; "o exclusivo" 30 %, 0,43 / 0,27. Concuerdan.
- **Rival flojo.** En "y" la parte verdadera nunca vale 0 donde la salida es 1. Quedarse con las que cumplen eso y elegir la que menos veces vale 1 gana a la información, con h fuera del lenguaje (300 mundos): 0,60 / 0,47 (N=30), 0,97 / 0,93 (N=60), 0,64 / 0,50 (30 %, N=60), 0,98 / 0,94 (30 %, N=120).
- **Con las dos mitades en el lenguaje** (60 mundos, 80 datos), ese filtro más una tabla de parejas para "o exclusivo" halla la ley en 1,00 / 1,00 / 1,00 (y / o / o exclusivo), con 6.239, 3.955 y 390 pruebas de media en vez de 16.380. Las 5 más informativas: 0,98 / 1,00 / 0,30. La correlación simple empata con la información.
- **Qué queda:** la información sirve cuando no se sabe qué operación une las partes. Mi rival sí lo supone o lo prueba.
- **Conocido:** puntuar cada pieza por su información con la salida, dejando el resto como ruido, es la decodificación por separado en pruebas por grupos (Malyutov y Mateev 1980; Scarlett y Cevher, arXiv 1710.08704).

## 36. La duda como tramo
- **Pruebas:** correctas. T1 comprobado con 2 y 3 respuestas en 1.500 listas nuevas, 0 fallos. T4 con 5 sitios: 0,50 y 1,156, igual que el autor. La tabla "rectas" se repite igual.
- **Vacío parcial:** T2 dice que los nodos de un árbol son tramos de sus hojas. T4 solo vale para la aguja.
- **Utilidad:** PHI CORE guarda la historia. Con ella se rehace la duda exacta y se reelige la pregunta, que necesita menos preguntas que el tramo con resto (2,12 frente a 2,35; 4,75 frente a 5,18). El ahorro es de unas decenas de bits por objeto (7 datos, unos 49 bits, frente a 13,2) y no cuenta la lista compartida. Solo interesaría con muchísimos contextos y sin historia.
- **Conocido:** el resto irredundante es el conjunto de compresión del espacio de versiones (Wiener, Hanneke y El-Yaniv, arXiv 1404.1504), y s es el número estrella. No encontré escrito T4.

## 37. De datos a teorema
- **Pruebas:** correctas. T2, con código propio (3 valores r=1; 2 valores r=2): 11.276 casillas con todos los patrones vistos, 0 sin forzar.
- **`certifica`, que el autor no había ejecutado, funciona tal como está escrita.** Con r correcto, 93 de 100 mundos demostrados y 0 falsos. Con r=1 supuesto y r=2 real, 42 de 60 delatados y 18 demostrados, 0 falsos con 120 observaciones al azar.
- **El peligro sigue:** repetido `terco`, 23 conductas falsas de 72 cerradas. La prueba dirigida para pronto y casi no pone a prueba r. Conviene añadir observaciones al azar antes de decir "demostrado".
- **Conocido:** aprender la estructura con número de padres acotado es SLF-Rmax (Strehl, Diuk y Littman 2007) y k-Meteorologists (Diuk, Li y Leffler 2009). T1 es espacio de versiones y T4 un invariante inductivo. No pude leer el texto completo de 2007 para comparar la cuenta de T3.

## 38. Peldaño
- **Teorema, corolarios y tope imposible:** correctos.
- **Conjetura K+s+2r: FALSA.** Una letra de entrada. h suma 1 módulo L a cada celda y añade un 0 (s=1). Su imagen exacta son las bajadas cíclicas acabadas en 0, con r=L+1, certificada con `exacta` del autor y mínima. El mundo cuenta los ceros leídos con K estados y se equivoca en el que hace K. El primer desacuerdo llega a tamaño (K-1)L+2. Con K=4, L=6 es 20, y la conjetura decía 19; con K=6, L=7 es 37 frente a 23.
- **Consecuencia buena para el autor:** el tamaño necesario crece como r·K, así que la cota r(K+s) tiene el orden correcto (37 frente a 56). "La cota es holgada" era un efecto de mirar casos diminutos. No se puede abaratar el examen a K+s+2r.
- **Cifras:** `aprende` se repite entera, incluido el fallo de sumas módulo 3.
- **Conocido:** garantizar igualdad frente a cualquier implementación con pocos estados de más es el método W (Vasilevskii, Chow). No encontré la versión con listas e imagen exacta.
- **Utilidad:** exige mundos plegados de una pasada, sin ruido y con la lista entera a la vista. Falta compararlo con los demás lenguajes.

## 39. Copias pequeñas
- **Pruebas:** T1, T2 (también el paso delicado que excluye k*=m), T3 y T4, correctas. Fuerza bruta propia sin monoide, con 2 y 3 letras y m de 2 a 5 (576 mundos): ningún choque por encima de m (cabo) ni de m+1 (centro). Verdad centro con m=3, 120 mundos: todos chocan en longitud 2 o 3 (cota 23, muy holgada).
- **T3 no es nuevo en lo esencial.** Las leyes de dos copias son autómatas de enrejado, equivalentes a los celulares de un sentido en tiempo real, cuya equivalencia ya consta como indecidible (Malcher). De ahí sale directamente que no hay N(v) calculable.
- **La máquina se fía de más.** En semillas nuevas (900 y 901), el núcleo dijo "fiable" en las 12 pasadas: con 0,53 y 0,51 en espejo3 sin eco, 0,58 en una de cola5 y 0,54 a 0,62 en tres de cruz. El eco ayuda (espejo3 a 0,86 y 0,79; cola5 a 1 y 1). Son dos semillas.
- **Antes de enchufar:** no llamar fiable a una ley con casillas de g sin ver, y medir si el eco perjudica a los otros lenguajes.

## Lo que no hice
No probé nada con todos los lenguajes de PHI CORE a la vez. La búsqueda en la red fue corta (seis consultas, leyendo resúmenes): "no encontré" no significa inédito.
