# Bloques C: PHI-102–103, 104–107 y 111–113 (reconstrucción nuestra, 23-12-2026)

Los programas originales de PHI no existen. Lo que hay aquí lo hemos **reconstruido nosotros** a partir de la historia y de `PHI_Maestro.md`. Los supuestos van marcados con `[S]` en la cabecera de cada programa. Los supuestos naturales se fijaron **antes** de ejecutar y no se ajustaron después. Todas las cifras salen de `salidas/` (Python, un proceso, con `nice`).

| Bloque | Programa | Salidas |
|---|---|---|
| 102–103 | `phi102_103_ida_proyecciones.py` | `phi102_103_L6.txt`, `phi102_103_L8.txt` y `phi102_103.txt` (L=10: solo las semillas 102 y 103; se cortó a los 58 s) |
| 104–107 | `phi104_107_cotas_algebraicas.py` | `phi104_107_gl4.txt`, `_n6.txt`, `_n8.txt`, `_tres6.txt` |
| 111–113 | `phi111_113_reversibilidad.py` | `phi111_113_grupo.txt`, `_elementos.txt`, `_grande_01.txt` + `_grande_2.txt` (`_grande.txt` es el corte parcial de los dos primeros mundos, con las mismas cifras) |

## PHI-102–103: IDA* con 10 cotas de proyección en 5 bits

- **103, cifra exacta y demostración.** La tabla de una pareja de columnas tiene **930** estados, y 10 parejas dan **9.300**. |GL(5,2)| = 9.999.360.
  - *Por qué:* AP son dos columnas de una matriz invertible, así que forman una pareja de vectores independientes. GL(n,2) mueve cualquier pareja independiente a cualquier otra. Por tanto, el número de estados es (2ⁿ−1)(2ⁿ−2), que da 930, 3.906 y 64.770 para n = 5, 6 y 8.
  - *Es una cota válida* porque (EA)P = E(AP) e IP = P, de modo que d_P(AP) ≤ d(A).
  - Basta **una** tabla si se renombran los cables.
- **102, el efecto sale y la cifra no.** Con 20 objetivos, las consultas bajan así respecto a «consultar las 10»:

| L (puertas) | perezosa | adaptativa (mover al frente) | filas gratis + adaptativa |
|---|---|---|---|
| 6 (3 semillas) | 70–77 % | 81,3–82,5 % | 93,2–95,9 % |
| 8 (3 semillas) | 73,9–76,9 % | 82,2–82,6 % | 93,7–95,3 % |
| 10 (2 semillas) | 73,9–75,3 % | 81,8–82,3 % | 94,3–96,5 % |

  - El documento da **88,44 %**. Nuestra lectura natural («adaptativo» = mover al frente) se queda en un 82 % y nunca da 88,44.
  - *Demostración corta:* la evaluación perezosa poda exactamente los mismos nodos que el máximo completo, así que el árbol y la respuesta son idénticos (comprobado: mismas distancias). Solo cambian las lecturas de tabla.
  - En tiempo, la variante adaptativa ahorra un 64–78 % frente a «las 10» (el documento da 36,57 %).
- **Rival fuerte: búsqueda bidireccional en anchura sin tablas.** En tiempo empata o gana a todo:
  - L=8: 57–89 ms, frente a 70–97 ms de la mejor variante con cotas (en L=6 empatan: 13–33 ms frente a 12–31 ms).
  - L=10: 205–265 ms, frente a 836–1.045 ms de la mejor y 1,6–3,0 s de la adaptativa.
  - **Lo que no funciona:** con estas cotas, IDA* no supera a una búsqueda ciega desde los dos lados en 5 bits.

## PHI-104–107: cotas por proyecciones XOR (6 y 8 bits)

- **104/105, el efecto sale y la cifra no.** Se toman todas las proyecciones de rango 2 («columnas XOR»): 651 en 6 bits y 10.795 en 8 bits. Las cuentas siguientes son veces que mejoran la cota de **parejas + filas/columnas** sobre 300 + 300 matrices:

| Familia | 6 bits | 8 bits | Total de 600 | Solo frente a parejas |
|---|---|---|---|---|
| uniformes en GL(n,2) | 96 | 134 | **230 (38 %)** | 235 |
| palabras de 2n puertas | 103 | 137 | **240 (40 %)** | 351 |

  El documento da **155/600 (25,8 %)**, que no sale con ninguno de los dos supuestos naturales.
- **Exacto en GL(4,2)** (20.160 matrices con su distancia real): la cota media sube de 4,462 (parejas + filas/columnas) a 4,649 (con XOR), frente a una distancia media de 5,685. Las cotas exactas pasan de 3.969 a 5.349. En GL(3,2) pasan de 124 a 133 de 168.
- **Rival fuerte: la proyección a tres columnas** (una tabla de 234.360 estados, n=6) gana claramente a las XOR de dos columnas:
  - uniformes: la terna es mayor en 284/300 y la XOR-2 solo en 1/300;
  - palabras: 191/300 frente a 7/300.
  - Las 16 tablas XOR suman 62.496 estados. Con 3,7 veces más memoria, la terna da mucho mejor cota.
- **107, demostración y comprobación.** d(XQ, PQ) = d(X, P) para Q ∈ GL(2,2), porque las puertas actúan por la izquierda y Q por la derecha. Además, d(RX, RP) = d(X, P) si R permuta cables.
  - Comprobado con BFS separados en 53.760 pares de 4 bits: **0 fallos**.
  - Consecuencia: una tabla por órbita. En 6 bits son **16** tablas para 651 subespacios (3.906 matrices P); en 8 bits, **32** tablas para 10.795.
- **106, compatible.** Hay 6.600 decisiones del tipo «¿L(A) > t?», con t = 0..10. El orden aprendido ahorra solo un 0,6–1,4 % de consultas frente al fijo, y el tiempo no mejora de forma consistente (son milisegundos con ruido).
  - Casi todo el coste está en las respuestas «no», que obligan a mirarlo todo: en 6 bits uniformes, el aprendido gasta 803.351 consultas y un oráculo perfecto 797.600.
  - Esto concuerda con «sin ventaja temporal».
  - La preparación de 8 bits nos cuesta 2,65 s con numba, frente a 38,48 s del documento; no son comparables.

## PHI-111–113: transferencia de reversibilidad

Cómo lo reconstruimos: observar cada operador en todo el conjunto (se cobra), comprobar que es biyectivo, invertirlo por tabla y buscar en dos direcciones. Siempre son 300 búsquedas, y las distancias se comprueban iguales.

| Variante | una dirección | reversible (con aprendizaje) | ahorro | rival «mapa» |
|---|---|---|---|---|
| grupo (como `e1`: inicio fijo) | 12.644.955 | 577.793 | **95,43 %** | 496.710 (**96,07 %, gana**) |
| elementos (mod 1009, registro de 8 bits, S8) | 4.123.141 | 382.691 | **90,72 %** | 8.712.404 (pierde) |
| grande (mod 10007, registro de 10 bits, S8 con 3 generadores) | 6.589.571 | 613.872 | **90,68 %** | 17.183.988 (pierde) |

- **El efecto sale y la cifra no.** El documento da 84,36 %; nosotros, un 90–95 %. El tiempo baja en proporción parecida: 9,86 s → 0,49 s en «grupo».
- **Lo que no funciona:**
  - Si el inicio es siempre el mismo, un único mapa en anchura reutilizado gasta menos que la reversibilidad.
  - Aprender los inversos solo compensa si el conjunto es pequeño frente al coste de buscar. En el registro de 10 bits, aprender cuesta 21.504 de 262.962 evaluaciones.
  - No hemos medido el rival que usa la estructura de grupo (d(s,t) = d(e, s⁻¹t) con un único mapa). En S8 seguramente ganaría.
- *Demostración corta:* con b operadores y distancia d, una dirección expande del orden de b^d estados y dos direcciones del orden de 2·b^(d/2). Ir hacia atrás solo es posible si cada operador es biyectivo, y eso se comprueba con |X|·|G| observaciones.

## Útil para el núcleo

1. **Certificar con cotas inferiores baratas y perezosas.** Primero la cota gratuita y después las tablas, parando en cuanto una basta. El resultado es el mismo y gasta un 93–96 % menos de consultas. Pero hay que compararlo siempre con la búsqueda ciega bidireccional.
2. **Proyecciones como cotas válidas** (d_P(AP) ≤ d(A)), con una tabla por órbita de simetría. Para que la cota mejore, conviene subir de dimensión (ternas) antes que multiplicar proyecciones de dimensión 2.
3. **Detectar la reversibilidad en lo observado** (cada operador es biyectivo) y activar entonces la búsqueda hacia atrás. Solo cuando el inicio cambia; si es fijo, gana guardar un mapa.
