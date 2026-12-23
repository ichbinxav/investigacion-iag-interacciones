# PHI-03, 51-55 y 65-70, reconstruidos

> Son programas **nuestros**: los originales no existen. Los supuestos están en la cabecera de cada uno, y las salidas en `salida_*.txt`. Todo es simulado.

## En corto

- **Ninguna cifra sale igual.** Sin las condiciones originales, tampoco se puede decir que fueran falsas.
- **Aguantan ante un rival fuerte:** aprender frecuencias (03) y saltar ciclos (54, que es exacto).
- **No aguantan:** las parejas de pasos (51), la transferencia (53) y la macro inventada (65). El efecto existe, pero un método conocido y sencillo gana.
- **El fracaso en familia nueva (68) se repite**, y hay una demostración corta de por qué.

## Resultados

| PHI | Documento | Reconstrucción | Frente al rival fuerte |
|---|---|---|---|
| 03 | 6.360 / 8.007 / 28.259 | 6.917 / 8.000 / 30.000 con frecuencias Zipf 1 | A un 0,6 % de quien ya sabe las frecuencias. Si todas las leyes salen igual, no ahorra (+0,3 %) |
| 51 | −46,86 % de operaciones, −6,8 % de tiempo | −49,3 % con las 9 parejas y −26,9 % con 4; en tiempo, **+24 % y +101 %** | Bloques de 7 pasos: −84 % de operaciones y −40 % de tiempo |
| 52 | fórmula | Fórmula correcta | La regla sin saber el futuro gasta entre 1,32 y 1,68 veces el óptimo. **Aquí compilar siempre fue mejor** en los cuatro repartos |
| 53 | −84,29 % | De −32 % a −99 % si los sistemas se repiten; **0 % si no** | Guardar todo lo visto empata en permutaciones y afines. En las demás, PHI gasta entre 2,6 y 11 veces más |
| 54 | sin cifra | Todas las respuestas exactas | Es detección de ciclos, conocida |
| 55 | sin cifra | Elegir método: 7.141 evaluaciones frente a 12.076 del grafo | Fiarse de 10 pruebas da **270 fallos de 600** si cambia un solo punto |
| 65 | −23,50 % con aprendizaje | −21,2 % | Un solo banco para todos: 1.765 frente a 3.301. Con el último paso hacia atrás: **440** |
| 66 | sin cifra | No se pierde capacidad | Pero en 11 problemas sin resta la macro cuesta un 81 % más |
| 67 | sin cifra | Dos macros: 9.674 con aprendizaje frente a 55.854 | El rival hacia atrás, sin macros: 2.910 |
| 68 | +141,79 % en familia nueva | +80 %, +49 % y +111 % en tres familias nuevas | Un banco sin macros gasta entre un 88 y un 96 % menos |
| 69 | sin cifra | Repartir 4:1 limita el daño al +25 % | El interruptor que probé no protege: de +34 a +55 % en las familias nuevas |
| 70 | evolucionar costó 234.848 | 1.237.472; abandonar pronto ahorra un 35 % con la misma elección | Compartir el banco ahorra un 84 % |

**PHI-68, además:** en nuestra versión las macros tampoco ganan en su propia familia (+7 %, y +33 % con tareas más largas). Inventarlas no se amortiza nunca. Recorrer el espacio entero una vez cuesta 28.308, menos que evolucionar.

## Demostraciones cortas

1. **Frecuencias (03).** Con recuentos+1 y código de Shannon, las consultas son ≤ N(H+1) + log₂ C(N+K−1, K−1), para cualquier secuencia. Aprender cuesta O(K log N) en total. Comprobado en 100 secuencias.
2. **Transferencia (53).** Si no se sabe nada de la función, ningún algoritmo exacto baja de |U|−1 evaluaciones, con U los puntos que hay que atravesar. Guardar todo lo visto gasta como mucho |U|: no se puede mejorar.
3. **Banco común (65).** El orden de búsqueda no depende del problema. Por separado se paga la suma de los costes; con banco, solo el mayor.
4. **Fracaso fuera (68).** La suma de costes sobre las F funciones es ≥ F(F+1)/2 con cualquier lenguaje. Lo ganado menos lo perdido no pasa de R, lo que la base desperdicia en repetidas. Una macro especializa el buscador, no lo mejora. Con las 9.435 funciones y las macros del documento: gana 1,18 millones y pierde 58,06.
5. **Cuándo inventar (52).** Inventar cuando lo perdido llega al coste D: se gasta menos que el óptimo + D + s, sin saber el futuro.

Son argumentos nuestros sobre ideas conocidas (Laplace y Shannon, alquilar o comprar, ningún buscador gana en todo). No los presento como nuevos.

## Qué llevar al núcleo

- **Sí:** probar primero las leyes que más han salido, con recuentos+1. Si el mundo cambia, olvidar un 2 % por tarea: 5.698 frente a 6.362 consultas.
- **Sí:** un solo banco de expresiones para todos los problemas, y mirar el último paso hacia atrás.
- **Sí:** guardar cada transición vista y saltar los ciclos.
- **Sí:** abandonar una variante en cuanto ya pierde.
- **Con cuidado:** macros solo si ganan al banco común, contando el aprendizaje, y siempre con reparto 4:1.
- **No:** dar una ley por segura con pocas pruebas al azar.

## Avisos

- En PHI-03 deduje de las propias cifras las 2.000 tareas, las 16 leyes y, en la variante, las 14 preguntas. Que las fijas y las adaptativas se parezcan **no confirma nada**.
- El rival hacia atrás (65-67) y las tareas largas (68) los añadí después de ver los primeros resultados.
- Los problemas de 65-67 los elegí yo. En 67, los cuatro de examen contienen la segunda macro.
- En 51 las operaciones no incluyen consultar la tabla. Los tiempos son de Python con el Mac ocupado: valen las proporciones, no los milisegundos.
- La variante evolutiva de 65 baja de 3.365 a 2.359 evaluaciones sin contar aprender la macro, y sube de 1.785 a 2.140 en el control. Es la mediana de solo 9 semillas.
