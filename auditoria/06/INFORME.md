# Auditoría 06: phi/busqueda_circuitos

## Veredicto

Los programas son correctos en lo que he probado y sus salidas guardadas cuadran con lo que se dice de ellos en `phi/INFORME.md` y en `phi/monta_recovery.py` (líneas 42–55). No he encontrado ningún fallo de código que cambie una cifra. Lo que hay que corregir es el texto: **«un buen Gauss también da 579, ahorro 0 %» solo es cierto con 3 bits.** Con 4 bits la tabla exacta ahorra un 2,4 % y con 5 bits un 6,3 % frente al mejor Gauss. Además, el rival que da 579 es algo más que «probar los seis órdenes».

## Fallos, por gravedad

**Medio, texto que dice de más.** `phi/INFORME.md`, líneas 72 y 120: «Un Gauss que prueba los seis órdenes de columnas también da 579: ahorro cero».
- Medido (`t1_que_rival_da_579.py`): con solo los seis órdenes sobre A salen **585** (162 de 168 óptimas). Para llegar a 579 hace falta además una de dos cosas: probar A, su traspuesta, su inversa y la traspuesta de la inversa (es lo que hace `d1_sintesis.py:32-34`), o probar las dos formas de eliminar (`dos` y `jordan`).
- El 0 % solo vale para GL(3,2), que es exactamente lo que afirmaba PHI‑95/98. Cuando crece el tamaño, el mejor Gauss se aleja del óptimo:

| Bits | Mejor Gauss frente al óptimo | Gauss óptimo en | Origen |
|---|---|---|---|
| 3 | +0,0 % (579 / 579) | 168/168 | `d1_sintesis.txt`, y `t1` |
| 4 | **+2,46 %** (117.432 / 114.610) | 17.396/20.160 (86,3 %) | `t2`, el grupo **entero** (antes era una muestra de 2.500: +2,3 %) |
| 5 | **+6,7 %** (17.476 / 16.376) | 1.029/2.000 (51 %) | `t3`, 2.000 matrices al azar, óptimo exacto con la tabla de 10 M |

  Con 5 bits, PMH queda a +18,5 % y el Gauss de libro a +69,6 %. **Texto propuesto:** «Con 3 bits, un Gauss que prueba 4 formas × 6 órdenes también da 579 (0 %). Con 4 bits la tabla ahorra un 2,4 %, y con 5 bits un 6,3 %. Pasados los 5 bits la tabla no cabe.»
- Supuesto oculto: el mejor rival (4 formas × órdenes) se eligió viendo GL(3,2), que es el mismo conjunto en el que se evalúa. Por eso el 0 % con 3 bits está algo a favor del rival. Con 4 y 5 bits no hay ese ajuste.

**Leve.** `b4_semilla_bidir.py:43-63` busca la cifra 330.504 en 14 semillas, 3 formas de sortear, 9 variantes y cada prefijo de hasta 400 objetivos. Son miles de comparaciones. Aun así la coincidencia es creíble: solo aparece donde es natural (semilla 96 = número del experimento, n = 100), y `choice` y `sample` sacan los mismos objetivos, así que no son dos aciertos independientes. Convendría decirlo junto a la «A» de `monta_recovery.py:53`.

**Leve.** `f1_certificado.py:17` llena la tabla con `mini[clave(v)] = …` sin comprobar nada; si dos estados con la misma clave tuvieran exceso distinto, ganaría el último. No pasa: `c2_tabla_minima.py:17` comprueba que es función en 5 bits, y su salida da 0 errores en 4, 6, 7 y 8 bits. **Más allá de 8 bits no está demostrado**, así que la cota no está garantizada para n > 8.

**Bien, en una línea cada uno:**
- 812 y 579 (`b1_gauss.txt`) y 1.396.119 / 26.058 (`a8_confirma21.txt`) salen, y en `a8` con cuatro reglas de turno distintas.
- 128.904 y 40.824 salen con la misma receta y semilla (`b3`). Su cálculo de la probabilidad de acertar por azar (línea 41, valores múltiplos de 12) es correcto.
- `e2`: 0 fallos frente a fuerza bruta.
- Las comparaciones de tiempo de PHI‑21 incluyen el coste de construir la bola (`a8:46`). Las razones ≈80× y 3,8× cuadran con la salida.
- La cota inferior nunca certifica en falso: 0 de 20.160 en el grupo entero (`t2`).

## Mejoras medidas (antes → después)

1. **Certificación «solución rápida + cota» sobre GL(4,2) entero, no sobre una muestra:** 541/2.500 = 21,6 % → **4.527/20.160 = 22,5 %**, 0 certificados falsos. Mejor Gauss óptimo: 86,9 % → **86,3 %**. Sobrecoste: +2,3 % → **+2,46 %**. El «22 %» de `phi/INFORME.md:18` queda confirmado de forma exacta.
2. **Hueco Gauss–óptimo en 5 bits**, que no estaba medido: +6,7 % (n = 2.000). Cambia la lectura de PHI‑95/98: la tabla exacta sí aporta algo con 4 y 5 bits, aunque poco y solo mientras cabe en memoria.
3. **Quién da 579 de verdad** (`t1`): seis órdenes solos = 585; con las formas o con jordan = 579; el intercambio de 3 XOR con 4 formas × 6 órdenes = 609.

Archivos: `t1_que_rival_da_579.py`, `t2_gl4_completo.py` (argumentos: carpeta, trozo, número de trozos), `t3_gl5_muestra.py` (carpeta y tamaño; usa numba y unos 75 MB de memoria, no guarda nada) y `salidas.txt`. Todo se ha ejecutado con `nice -n 19` y un solo hilo, importando los módulos originales sin tocarlos.

## Qué ayuda a PHI CORE y qué no

- **Sí:** el patrón de `f1`, una solución barata y una cota barata que, si coinciden, certifican; si no, la máquina dice «no lo sé». Nunca se equivoca: 0 falsos en 20.160. Encaja como comprobación aparte en `ajusta`/`repara`.
- **Sí:** el patrón de `c2`. Es una regla aprendida en un caso pequeño (106 casos en 5 bits) que se comprueba entera en tamaños mayores (de 4 a 8 bits) antes de usarla.
- **No:** las tablas completas y las búsquedas bidireccionales. Son técnicas de libro, crecen de forma exponencial (GL(8,2) tiene 5·10¹⁸ matrices; cubierto 0 de 6) y no tienen que ver con descubrir leyes.
- **No:** las macros (`a11`). Acortan los programas entre un 28 y un 48 % pero encarecen la búsqueda entre un 39 y un 148 %.

## Lo que no he mirado

- No he vuelto a ejecutar los programas originales. Me he fiado de las salidas guardadas en `salidas/`, salvo lo que recalculan `t1`, `t2` y `t3`.
- Solo he leído por encima o no he leído: `a2–a7`, `a9–a12`, `b2`, `b5`, `b6.py` (salvo `b6_cotas_lib`), `c1`, `c3`, `d3`, `d4` y `e1`.
- No he comprobado las cifras C (PHI‑102/103, 104/107 y 111/113) contra el documento original. No he abierto `phi_core/universos`.
