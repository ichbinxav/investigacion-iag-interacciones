# Recalcular solo lo que cambia, con parada temprana certificada

## Respuesta

**En cálculos, sí; en tiempo, casi no.** Caso: buscar el dígito más parecido en una tabla de 1.000 dígitos reales, con el 1 % de las filas cambiando en cada ronda y las consultas fijas.

| La propuesta frente a… | Cálculos | Tiempo de procesador |
|---|---|---|
| Rehacerlo todo | −99,8 % | −98,9 % (−97,4 % si se rehace con librería de matrices) |
| Caché normal por resultado (cualquier cambio en la tabla la invalida) | Igual que rehacer (DEDUCIDO) | Igual que rehacer (DEDUCIDO) |
| **Caché incremental bien ajustada (el rival serio)** | **−79,5 %** | **−14 %** (de 11 a 18 % según el calendario) |

- **Casi todo el ahorro frente a rehacer viene de recalcular solo lo cambiado**, algo que ya se hace. Lo que añade la parada certificada es la última fila.
- **El criterio previo de tiempo (mitad o menos) no se cumple.** Los de exactitud y cálculos, sí.
- Con un 10 % o más de filas cambiadas, una librería de matrices aplicada solo a esas filas empata o gana en tiempo.
- Con datos al azar, la parada quita solo un 18,5 % de los cálculos y **tarda un 51 % más**.
- No se ha medido energía ni dinero. No se deducen de aquí.

**Qué certificado se da.** *Basta*: exacto, sin riesgo, en cada respuesta. *Con menos no se puede*: sí se calcula a posteriori en dos calendarios, pero la propuesta **no lo alcanza**: hace unas 5,2 veces más términos que el mínimo.

## Qué se probó

Criterio escrito antes: [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md). Los dígitos son reales (`digits` de scikit-learn, 64 píxeles); **el calendario de cambios es simulado**, y esa es la mayor debilidad. Son 200 consultas de examen, distintas de las 97 de ajuste, y 20 rondas por calendario. El ajuste eligió guardar los 4 mejores en ambos métodos incrementales. La parada comprueba cada 4 píxeles para ahorrar cálculos y cada 32 para ahorrar tiempo.

«Cálculos» suma los términos (resta, cuadrado, suma) y las comparaciones y consultas a la lista, cada una contada como uno. Ahí está incluido el coste del certificado: el 22 % de los cálculos de la propuesta. El tiempo es de C optimizado, con un solo proceso.

## Resultados

MEDIDO. Cálculos en % de rehacerlo todo; tiempos en microsegundos por ronda. En todas las condiciones, **cero respuestas distintas** de rehacer.

| Filas cambiadas | Consultas nuevas | Cálculos: incremental | Cálculos: propuesta | Tiempo: incremental | Tiempo: propuesta | Tiempo: rehacer con matrices |
|---|---|---|---|---|---|---|
| 0,1 % | 0 | 0,11 | 0,03 | 3,7 | **4,0 (pierde)** | 500 |
| 1 % | 0 | 1,01 | 0,21 | 13,1 | 11,3 | 436 |
| 10 % | 0 | 10,3 | 2,0 | 109 | 84 | 487 |
| 30 % | 0 | 30,9 | 5,9 | 323 | 245 | 436 |
| 100 % | 0 | 115 | 23,2 | 1.243 | **937 (pierde con matrices)** | 530 |
| 1 % | 10 % | 10,8 | 3,1 | 126 | 114 | 458 |
| 10 % | 10 % | 19,3 | 4,7 | 214 | 190 | 534 |
| 30 % | 10 % | 37,8 | 8,4 | 405 | 327 | 448 |
| 1 %, datos al azar | 0 | 1,01 | 0,82 | 11,9 | **18,0 (pierde)** | 413 |

Las filas del 1 % son medias de cinco calendarios; las demás, de dos. Falta la condición de 100 % de filas y 10 % de consultas nuevas.

- **Si cambia todo, sobra la memoria.** Rehacer con parada temprana hace el 21,8 % de los cálculos, menos que la propuesta (23,2 %).
- **Si nadie avisa de qué ha cambiado**, hay que comparar la tabla entera una vez por ronda. Al 1 %, la ventaja en cálculos baja del 79,5 % al 53 %; en tiempo queda en un 15 %.
- **Rival añadido después de ver los resultados:** librería de matrices solo sobre las filas cambiadas. Tarda 35, 81 y 193 µs con el 1, 10 y 30 % de cambio, frente a 11, 84 y 245 de la propuesta. A ese rival no se le cuenta mantener la lista, así que su cifra es optimista.
- **Calcular menos no es leer menos.** Cada consulta para pronto, pero en píxeles distintos: entre las 200 consultas hace falta leer cerca del 55 % de los píxeles cambiados (dos calendarios, con el umbral ideal).

## Demostraciones

Hipótesis: distancia euclídea al cuadrado; tabla y consultas con valores enteros entre 0 y M; se conoce qué filas han cambiado; lo no cambiado no se ha movido.

**1. La parada basta (DEMOSTRADO).** Cada consulta guarda una lista y un umbral τ, con esta propiedad: toda fila fuera de la lista está a distancia ≥ τ, y las de dentro, a ≤ τ.

1. Tras un recorrido completo se cumple, porque τ es la distancia de la mejor fila expulsada o descartada (o infinito si caben todas).
2. Al cambiar filas, se quitan de la lista. Las no cambiadas siguen cumpliéndolo.
3. Para cada fila cambiada se suman términos no negativos. Si la suma parcial llega a τ, la distancia completa es ≥ τ y puede quedarse fuera. Si no llega, entra; si la lista rebosa, sale la peor y τ baja a su distancia.
4. Si la lista no está vacía, su primera fila está a distancia ≤ τ, y por tanto ninguna otra es más cercana. Si está vacía, se recorre todo. ∎

**2. Cuál es el mínimo (DEMOSTRADO, para una consulta aislada).** Sea b la mejor distancia entre las filas no cambiadas. Para una fila cambiada con unas celdas leídas, la distancia posible va de L (suma de lo leído) a H = L + Σ max(q, M−q)² sobre lo no leído. Ambos extremos se alcanzan, porque una celda no leída puede valer q, 0 o M.

1. Las filas son independientes. Una fila no cambiada queda certificada si y solo si L ≥ b en todas las cambiadas. Una cambiada w, si y solo si H(w) ≤ b y H(w) ≤ L(j) en las demás.
2. Si no se cumple, existe una tabla compatible con lo leído en la que esa respuesta es falsa. Por eso, ningún método determinista que solo lea celdas y nunca falle puede parar antes.
3. Con un umbral fijo, lo más barato en cada fila es leer primero los términos mayores (o, en w, los que más bajan H). Probar los 65 umbrales posibles de w da el mínimo exacto. ∎

Comprobado contra fuerza bruta en 150 casos pequeños, sin discrepancias (MEDIDO). En el examen: 80.790 y 81.050 términos mínimos, frente a 426.832 y 416.312 de la propuesta. El mínimo elige los píxeles conociendo ya sus valores, así que no es una meta alcanzable en general. **No está demostrado cuánto de ese factor 5,2 se puede recuperar.**

**3. Cuándo compensa recalcular solo lo cambiado (DEMOSTRADO en este modelo).** Se guarda solo el mejor. Cambia una fracción p de filas elegidas al azar con independencia de las consultas, y una fracción u de consultas es nueva. Una consulta nueva cuesta todo. Una repetida cuesta todo si cambió su fila ganadora (probabilidad p) y, si no, cuesta p. En total:

> coste / rehacer = u + (1−u)(2p − p²), y el ahorro es (1−u)(1−p)²

Sin contar apuntes ni avisos, **ahorrar la mitad exige (1−u)(1−p)² ≥ ½**: con consultas fijas, hasta el 29,3 % de filas cambiadas; con un 50 % de consultas nuevas, solo si no cambia nada. Guardar varios candidatos mejora esto, pero sin parada temprana el ahorro nunca pasa de (1−u)(1−p).

## Qué significa para el producto

- **Sirve** donde cada cálculo se paga por separado (comparaciones caras, llamadas a otro servicio, chips sin cálculo en bloque), hay poca novedad y los datos tienen estructura. Es DEDUCIDO: no se ha probado en ninguno de esos casos.
- **No sirve** como acelerador general de búsquedas pequeñas en un procesador moderno: calcular 64 números seguidos es casi tan rápido como decidir si parar.
- **No es una técnica nueva** (CONOCIDO). Parar una distancia a medias se atribuye a Bei y Gray, 1985; lo describen [este trabajo](https://cs.uef.fi/pub/franti/papers/Virmajoki/PNN-PDS-MPS.pdf) y otros. Guardar candidatos de reserva es de [Yi y otros, 2003](https://home.cse.ust.hk/~yike/topk/icde03.pdf). Ambas fuentes se han visto solo en el buscador, no leídas enteras.
- **Lo vendible sería** el registro comprobable de cada respuesta y un selector que elija entre incremental, matrices y parada según cambio y novedad. CONJETURA: ese selector no está hecho.

## Abierto

- Repetirlo con un registro real de cambios y consultas; aquí el calendario es inventado.
- Filas mucho más largas o cálculos más caros, donde la ventaja en cálculos podría pasar a tiempo.
- Un índice de búsqueda exacta y una caché que retome cálculos a medias: rivales no probados.

## Incidencia y archivos

La primera ejecución fue cortada a los 60 segundos, **por encima del límite de 30 del encargo**; por eso falta una condición. Las otras dos tardaron 18 y 14 segundos. En el control al azar se repitió menos veces el reloj. La función `minimo` de `prueba.py` admitía umbrales imposibles; la corregida está en `verifica.py` y da las mismas cifras.

[nucleo_rec.c](nucleo_rec.c) y [prueba.py](prueba.py) (prueba; entera supera los 60 segundos), [prueba_azar.py](prueba_azar.py) (control), [verifica.py](verifica.py) (mínimo y rival de matrices), [resultados_digitos.json](resultados_digitos.json), [resultados_azar.json](resultados_azar.json), [verifica.json](verifica.json).
