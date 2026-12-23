# Refutación 6: resultados 21 a 24

| n | aguanta | novedad | utilidad |
|---|---|---|---|
| 21 | sí | variante | probar |
| 22 | corregido | variante | probar |
| 23 | corregido | variante | no aporta (no sube acierto; la garantía falla si la máquina olvida) |
| 24 | corregido | variante | probar |

## 21. La prima
- T1 a T5 repasados paso a paso: no encuentro fallo. T3 con k = 3 (el autor solo probó k = 2): 10 grafos de 2 y 3 vértices, 0 fallos. Repetido su exhaustivo de 3 estados: 0 fallos.
- Enchufe, miles de mundos de juguete (directo / corto / entero): fosos 93,4 / 99,7 / 100; corrientes 90,9 / 99,1 / 100. Observaciones de ensayo: 0 / 1,5 / 17.
- **Punto débil:** si la ley verdadera no está entre las rivales, casi toda la ganancia desaparece: 91,7 -> 92,4 y 88,6 -> 89,4. Tampoco la da ensayar entero (92,4 y 88,9).
- Rival "vecino" repetido con otra semilla (corrientes, una mentira, 100 mundos): 99 / 2,67 frente a 100 / 2,05. En éxito no hay diferencia clara; sí ahorro.
- Antecedente cercano: "Online Replacement Path" (Adjiashvili y otros, 2012): el fallo se descubre al intentar cruzar. Allí se minimiza la llegada en el peor caso, no las comprobaciones.

## 22. Simetrías
- T1, T2 y T4 correctos (T2: "exactamente 1/g" es solo aproximado si se muestrea al azar). La cota de T4 está demostrada para la invariancia.
- **T3 se vende de más.** Solo es verdad cuando epsilon -> 0. Con niveles de 2 estados y 100 estados, el cociente de las cotas es 0,50 con error 0,25 y 0,25 con error 0,4: ahí sí puede ahorrar la mitad o más. Además supone casillas independientes.
- **"0 simetrías falsas" solo vale para la tabla al azar.** En 9 mundos ordenados (máximo, umbral, valor absoluto...) el censo acepta desplazamientos falsos, a menudo en todas las corridas con 100 datos. Aun así acierta igual o más que tabla y vecino en las filas medidas (la de menor margen: máximo con 50 datos, .720 frente a .724).
- **El enchufe gana más de lo que decía el autor en su propio juguete.** Contra el núcleo con sus cuatro lenguajes, 120 observaciones: c=0, .425 -> .633 (8 semillas); c=1, .423 -> .614 (4 semillas). Mejora en las 12.
- **También hace daño, no "0 en el resto":** mundo con excepción por zona, 13 semillas: peor en 5, de 1,000 a .961 de media. Con memoria, 13 semillas: peor en 2 (-.15 y -.13), mejor en 1 (+.34).
- Arreglo sugerido: poner las leyes del censo junto a las normales y que la comprobación elija, en vez de sustituir los datos de ajuste.

## 23. Medida
- Teoremas 1 a 5 repasados: correctos con sus hipótesis. El 1 es pariente directo de Tsui y Weymark (1997): con velocidad = 1/coste y fallo = 0 es el caso con ceros, para el que el resumen ya anuncia imposibilidad con Pareto fuerte. El 5 es casi una definición.
- **La garantía no vale para la `curva` del enchufe.** El teorema 3 supone que un coste finito ya no cambia. `curva` da la primera marca tras la que no vuelve a fallar *hasta B*; con más presupuesto la máquina puede olvidar y pasar a "no resuelto". Ejemplo: con B = 300 el certificado da ganadora a [20,20,20] frente a [40,40,40]; con B = 1200 da ganadora a la otra.
- Simulado, 4000 parejas: olvidando con probabilidad 2 % por marca, el intervalo se desmiente 152 de 3817 veces y el certificado 23 de 2002; con 0 %, 0 y 0.
- Su simulación sale igual al repetirla: decide el 4 % y no predice mejor que contar resueltos.

## 24. Componer
- T1, T2, T4 y T5: correctos. Repetido su exhaustivo: 0 fallos.
- **T3 está mal enunciado.** Dice "decidir todos los compuestos", y con su definición (algo movido en A y algo en B) es falso: con m=2, v=2, k=1 basta 1 observación y la cota dice 3; con v=3 bastan 3 (cota 5); con v=4, 5 (cota 7). Es cierto para "decidir todos los puntos".
- **Contra el núcleo con todos los lenguajes** (el autor solo usó autómatas), 40 observaciones:
  - Sin ruido, 30 mundos: con zigzag y huecos +.002; no hay mejora (el autor daba +.063).
  - Con 10 % de ruido, 38 mundos: +.08, error típico de unas .04; el autor recomendaba no ponerlo ahí. La última tanda se cortó por tiempo con 8 mundos. Es un indicio.
  - Solo el lenguaje, sin huecos: sin mejora clara en ninguno de los dos casos.
- Parientes: aprendizaje exacto de juntas (Damaschke; Bshouty y Costa, 2017) y diseños conectados.

## Límites
Portátil muy cargado y núcleo con límites de tiempo: las cifras del núcleo pueden variar. Búsqueda en la red corta y leída solo en resúmenes: no prueba que algo sea nuevo.

Programas: refuta_6_21.py (r | e), refuta_6_22.py (a | b), refuta_6_22n.py, refuta_6_22m.py, refuta_6_23.py, refuta_6_24.py, refuta_6_24n.py.
