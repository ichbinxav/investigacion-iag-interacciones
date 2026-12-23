# Refutación B7: notas 55 a 59

Pruebas repasadas a mano; programas propios `refuta_B7_*.py`. Búsquedas en la red pocas y genéricas: "variante" es juicio mío, no una revisión bibliográfica. Ningún enchufe se ha probado en PHI CORE.

| nota | veredicto | novedad | utilidad |
|---|---|---|---|
| 55 | corregido | variante | probar |
| 56 | corregido (hueco menor) | conocido | probar |
| 57 | corregido | variante | no aporta |
| 58 | corregido | variante | probar |
| 59 | corregido | variante | probar |

## 55. Auditor
**Aguantan los cuatro teoremas.** La identidad, la martingala (q·e^{θ(g−y)} + (1−q)·e^{−θy} = 1) y la deriva h·λ(q) − (K−1)/2 salen. Repetido: 242.544 casos sin fallo; rivales 0 %, 0 % y 3,9 %; familia 46–73 pruebas; +10–14 % frente a no tener garantía.

**Lo que cae: el rival era flojo.** Falta la hucha con garantía *cierta* y ε > 0, que su propio teorema 1 permite (Σx ≤ C + ε·Σmex) y que es un modo de su clase (`seguro`).
- Con ε = 0,2 y C = 50 (garantía ×1,2 + 50, sin azar) gasta menos que el auditor en las 8 semillas (6–9 % menos en total) y 30–36 % menos que intercalar ×1,2. Luego ganar a intercalar no prueba que la moneda haga falta.
- La moneda sí gana cuando se exige poco margen: a igual margen (510 + 1 %), auditor 46–73 pruebas por tarea y hucha cierta 431–472.
- "Qué separa" compara certeza con ε = 0 contra riesgo con ε > 0. Con ε > 0 la certeza también se libra de M: su gasto es del orden de (K/2)(1 + 1/ε). La ventaja real es quitar el factor 1/ε.

Parientes: bandidos conservadores, también con rival adversario.

## 56. Juntar medias soluciones
**Aguanta.** T3(b) comprobado en todos los subconjuntos de datos con k = 2 y 3 (80 y 6.560 casos, 0 fallos); 4 de 4 y 18 de 64 confirmados. La constante de T2 es buena.
- Hueco en T3(b): si ningún dato da 1, la fórmula es un O vacío. Se arregla con el Y de todos los padres.
- T1 es casi la definición, T3 es Post, P5 es el autómata producto. "De dos en dos se pierde para siempre lo no monótono" vale solo con guarda *ciega*; con un rasgo en la guarda no.
- C1 sigue abierta: mi cálculo no terminó a tiempo.

## 57. Cantidad de novedad
T1, T2, T3, T5, T6 y T7 aguantan (T7: 4.954 de 5.040, repetido; T6 repetido). T1 es sustituir una línea por su imitación.

**T4: el teorema es cierto; su medida, no.** En S_7 solo hay 3, 8 y 16 conductas de novedad 2..k para k = 2, 3 y 4. Las bibliotecas de "4", "11–12" y "27–28" piezas no existen: `57_experimento.py` recorta la lista a las que hay y cobra el número pedido. Con las piezas reales (k = 4: 16) mejora el 24,8 % de las metas, no el 0–0,2 %.
Además T4 cuenta cadenas repetidas. `lenguajes/programas.py` quita conductas repetidas (línea 157), así que ese umbral no le sirve.

**Criterio de elección.** Con 3 repeticiones mías vuelve a perder contra "la más nueva" en historias con rodeos (13,87 frente a 12,25) y empata con el largo en las limpias. No hay motivo medido para cambiar el orden de las macros.

## 58. Profundidad
T1 a T5 y el corolario 1 aguantan. Repetido con 300 leyes por grupo: 300/300 binarias, 298/300 con tres valores, nunca por encima; 1.215/1.215 mandos.

**Errores:**
1. "Las puertas que no anulan se quedan con el hijo más fácil" y "anular es lo único que da κ > 1" son falsos. "No son todos iguales" de 3 bits no es de interacción pura y tiene κ = 2.
2. ρ no reconoce leyes profundas: solo acota por arriba. Mayoría de 9: κ = 1, ρ = 2,46. Tablas al azar de 8 bits: κ = 1, ρ ≈ 4, lo mismo que una suma de 4.
3. **El enchufe falla si importan la mitad de los mandos o más**, porque usa la mediana como fondo: sumas módulo 3 de 2 de 2, 3 de 4, 4 de 4 y 4 de 6 mandos, 0 aciertos de 200; 4 de 12, 200 de 200. Arreglo: comparar cada D_i con D_0.
4. "La profundidad convierte la estadística en enumeración" vale solo para quien mira estadísticas de pocos mandos. Eliminación módulo 3, pasiva y sin saber k, halla la ley de su experimento con 200 ejemplos y 10 % de ruido en 6/6 mundos (n = 16 y 28; 3 y 6 intentos de media). Es un rival más fuerte que los suyos, aunque conoce la forma lineal.

## 59. Cortes arrastrados
T1, T3, T4 y T5 aguantan. T3 repetido (4.549 pares, 0 discrepancias) y T5 también (18/32, 432/3.248, 415/20.268, 16/4.648). Aviso repetido con código propio: calla 1,6 % y 13 %, falla 0.

**Falso: "con λ = 1/2 la cota 2s se alcanza".** Tras un paso el numerador 2(r − su) es par, así que hay como mucho s − 1 cortes además de c: **como mucho s + 1 estados**. Comprobado para s ≤ 39; se alcanza en s = 3, 5, 11, 13, 19, 29, 37. El 2s solo se da en s = 1; su programa guarda el mayor cociente y ahí vale 1. La cota 2s sigue siendo válida, pero no ajustada.

T3 es el tema de los desarrollos únicos en base no entera. El cruce de T5 es la submatriz 2×2 prohibida de las relaciones de Ferrers (escala de Guttman) aplicada a la tabla de Myhill–Nerode. La parte útil es el cruce y el aviso.

## Sin repetir
55 `mundoK` y `ruina`; 57 `unarias` y `circuitos`; 58 con n = 28; 59 casos 4 y 5 con su programa (el 2 no acabó en 38 s).
