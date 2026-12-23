# Refutación B4: resultados 40 a 44

Pruebas repasadas a mano, cifras repetidas en parte y programas propios (`refuta_B4_41.py`, `_42`, `_43`, `_44`, `_phi`). Las búsquedas en la red fueron pocas: "no encontrado" no es "inédito".

## 40. Geometría oculta: CORREGIDO, variante de algo conocido
- Las pruebas de los teoremas 1 a 4 aguantan con sus hipótesis. Repetidos `canje` (7/7), `exhaustivo` (142 mundos, 84 engañan a la igualdad, 0 a todo), `maquina` (35/35, 7000/7000), `trampa` y `espejo` (0 confusiones en 25 125).
- Corrección al resumen: "con una sola igualdad" necesita además una desigualdad por factor irreducible. Las 84 parejas de su propia tabla lo muestran.
- El criterio "finitas relaciones y finitos submódulos mínimos" tiene antecedente directo: un grupo es un punto aislado en el espacio de grupos marcados si y solo si tiene presentación finita y es finitamente discriminable (Cornulier, Guyot y Pitsch, arXiv math/0511714). Aquí es la versión para módulos, con recuento explícito. El teorema 1 es contar casillas.
- "Dimensión" es la dimensión sobre los racionales: da 4 a un mundo que cabe en un plano.
- Sin probar en PHI CORE. Exige salidas sin ruido y distintas en cada estado, y saber qué acciones son pasos y cuáles giros.

## 41. Conservación de la dificultad: CORREGIDO, conocido, no aporta
- T1 a T5 son ciertos, pero T2 es Kraft más Gibbs y el sello no interviene: la cota E_p[q-s] >= log2 sum 2^-s vale para CUALQUIER función s. Con números al azar en lugar del sello se cumple en 3000 de 3000 clases.
- La auditoría propuesta, sum 2^-(q-s) <= 2^-Phi, es falsa: falta el peso p. Con 4 llaves y el árbol óptimo da 2 contra un límite de 0,5. Falla en 3000 de 3000 clases al azar. Lo correcto es sum p·2^-(q-s) <= 2^-Phi, que equivale a sum 2^-q <= 1.
- Es falso que si q baja en A y en B la memoria esté actuando como fiada, y que lo ganado en un sitio se pague en otro. Pasar de un árbol correcto en todo H a otro también correcto mejora A y B a la vez en 49 de 3000 clases. Se conserva un suelo, no el esfuerzo.
- En llaves el suelo queda lejos del coste (hueco de K/2 aproximadamente), como ya decía el autor.

## 42. Cambio de representación: el teorema AGUANTA, el enchufe NO
- "Primera bajada = d-1" es correcto. Comprobado con otro programa, sobre todas las matrices invertibles: n=3 (8 subespacios) y n=4 (51) mod 2, y n=3 mod 3 (20), con 0 fallos. Repetidos su n=5 y tres filas del experimento.
- El rival es flojo: un voraz que solo mira cuántos mandos quedan. La ruta "sin tramo a ciegas" recorre 2^n formas, y ese coste no se cuenta en la comparación.
- Es FALSO que hoy la máquina no pueda crear esos rasgos. `programas` ya hace eliminación mod p. En el experimento que propone el autor (10 mandos, r=3, 200 observaciones) acierta 1,0 en 5 de 5 mundos míos, donde él predecía 0,7. No queda margen que ganar ahí.
- No encontré la igualdad publicada. La prueba es corta: k sumas mezclan como mucho k+1 columnas.

## 43. Azar útil: AGUANTA, variante de algo conocido
- Repasados T1 a T4. Repetido `43_comprueba.py`: 0 fallos.
- Ataque a la conjetura con descenso numérico en (N,S) = (3,2), (4,2), (4,3), (5,3): nunca baja del valor; se queda a menos de 0,001 por encima. Llamadas de longitud variable: tampoco bajan de la cota de T2. Sigue siendo conjetura.
- Antecedente: adivinar con memoria limitada (Huleihel, Salamatian y Médard, ISIT 2017) trata el adivinador sin memoria y el de intentos limitados, con sus estrategias óptimas. No pude leer el texto completo. No encontré el valor exacto del reloj (T3).
- Un contador de log2(N) bits gana a todo esto, como admite el autor. No hay ninguna medida dentro de PHI CORE. Cambiar la semilla por llamada es barato, pero está por probar.

## 44. Mirar o tocar: CORREGIDO, variante de algo conocido
- T1 a T4 aguantan con sus hipótesis. Repetido `activo`: 40/40 en las 8 filas y las mismas medias.
- Es FALSO que quien solo mira tenga que revisar unos C(n,k) grupos en los mundos medidos. Con m=2 toda función ciega es una paridad, y los 24 cubos latinos de orden 3 son lineales mod 3 (comprobados todos). La eliminación mod m, solo mirando, acierta 10/10 con n=48 y 64 datos, y 10/10 con n=200, k=5 y 220 datos (0,05 s), donde hay 2535 millones de grupos. T4 solo limita a quien mira por ventanas.
- El resumen dice que la parada falla como mucho k·m^-t si f es ciega. Eso solo vale para las latinas. Con m=4 e Y = [x1+x2 = 0 mod 4], t=6, parar a la primera ocurre en 0,058, contra una cota de 0,0005. Lo correcto es k(1-G)^t.
- Su predicción "sin lupa, PHI CORE se queda en sin ley" es falsa en su propio experimento (40 mandos, orden 3, 300 observaciones): `programas` acierta 1,0 en los 2 mundos que dio tiempo a correr.
- La búsqueda binaria de entradas relevantes es conocida (aprendizaje de juntas con preguntas: Bshouty y Costa, arXiv 1706.06934).
- Dónde sí hay hueco para la lupa: con cubos de orden 5 no lineales (40 mandos, 300 observaciones), `programas` se queda en "sin ley" (acierto 0,22). Es UN solo mundo: los otros dos no cupieron en el tiempo. El experimento justo es ese, no el de orden 3.

Límite de las pruebas en PHI CORE: solo se cargó el lenguaje `programas`, con mundos míos y muy pocos casos.
