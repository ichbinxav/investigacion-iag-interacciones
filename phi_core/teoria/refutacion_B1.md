# Refutacion B1: teorias 25 a 29

**Resumen.** Los teoremas de 25, 26 y 28 aguantan. En 27 y 29 hay un fallo en cada uno, pequeno y reparable. Ninguno es nuevo de raiz. Ninguna mejora esta demostrada dentro de la maquina completa, con sus cuatro lenguajes.

Programas propios: `refuta_B1_25_26_28.py`, `refuta_B1_27_29.py`, `refuta_B1_26_rival.py`, `refuta_B1_27_rival.py`.

| n | aguanta | novedad | utilidad |
|---|---|---|---|
| 25 | si | variante | no aporta |
| 26 | si | variante | probar |
| 27 | corregido | variante | probar |
| 28 | si | variante | probar |
| 29 | corregido | variante | no aporta |

## 25. Significado para actuar
- **Prueba.** T1 a T4 repasados paso a paso, sin fallo. Programa propio de T1 con 4 resultados, 5 planes y 300 familias al azar: 0 discrepancias (el autor llego a 3 resultados).
- **Cifras.** Repetidas T2, T4 y la tabla de eleccion: iguales. No repeti el programa lineal de T3; su ejemplo extremo lo comprobe con la desigualdad de la prueba, T=2 a 6.
- **Conocido.** El recuento de T1 es el de los *sistemas completamente separadores* (Dickson 1969, Spencer): misma condicion y mismo minimo por Sperner. T2 es corta (seminorma de oscilacion) y pariente de las distancias entre recompensas. T4 son medias de ciclo aplicadas a un producto.
- **Rival debil.** La ganancia (0,2170 a 0,0597) sale de un sesgo constante metido a mano en cada ley. Elegir por varianza del error equivale a dejar que cada ley ajuste una constante. Sin sesgo no gana (-0,0016 +- 0,0046), y `planifica.py` ya corrige el desvio reciente.

## 26. Analogia entre mundos
- **Prueba.** Teoremas 1 a 5 y el resultado negativo, correctos. Programa propio del teorema 1: 400 mundos, 258 homogeneos, 0 discrepancias. Los teoremas 4 y 5 son la cota de la union y la busqueda por menor error: ciertos, elementales.
- **Cifras.** Repetidas cerraduras, "dos especiales", fuerza bruta y biblioteca: iguales.
- **Rival que faltaba.** Intercambiar parejas de letras desde salidas al azar, con el mismo tiempo de procesador (60 mundos por fila, ruido 5%, 8 episodios de 12):

| letras | acierto de 26 | acierto del rival |
|---|---|---|
| 6 | 1,000 | 0,975 |
| 8 | 0,927 | 0,914 |
| 10 | 0,756 | 0,737 |
| 12 | 0,638 | 0,560 |

  La ventaja es pequena, y no calcule su margen de error. La anchura y los testigos no intervienen en el buscador practico. Con 10 letras me sale 0,756, no 0,81: sus filas eran de 8 mundos.
- **Conocido.** Cerradura de combinacion, cadenas de estabilizadores, homogeneidad. No encontre la combinacion exacta, con una sola busqueda.
- **Dentro de la maquina** sigue sin resultado: 4 filas del autor, dos suben, una igual y una baja.

## 27. Que obliga a contar
- **Fallo en T2.** La prueba dice que el monte n "fija `-` en todas" las casillas. Falso: ningun monte pulsa `-` con la bolsa vacia. Con n=2 hay 18 maquinas de 3 casillas que pasan todos los montes, y 12 hacen mal "vacia se queda vacia". Ejemplo: `+`=(1,2,0), `-`=(1,0,1), dice vacia solo en la 0; tras un `-` al empezar dice "no vacia".
- **Arreglo.** T2 vale para `+` entre 0 y n-1 y para `-` entre n y 1. Hay que decir que `-` en vacio queda libre, igual que `+` en n. El programa del autor tampoco lo miraba.
- **Lo demas.** T1 (K=2 y 3 con programa propio), T3, T4 y T5 correctos. T4 es inmediato y T5 es el palomar. La cota 4n-3 se queda corta desde n=3 (minimo 10, no 9).
- **Cifras.** Repetidos los exhaustivos y los minimos hasta n=5. En la bolsa con montes, semillas nuevas: con `deshacer` 60 de 60 dos veces; solo automatas, 3 de 60.
- **Rivales que faltaban.** Cada lenguaje por separado, con montes y dos semillas: `programas` 0 de 60 y `enteros` 0 de 60, los dos diciendo "fiable". El hueco es real. No probe `continuo` ni los cuatro juntos.
- **Limite.** La idea de tachar la escribio una persona. No demuestra que la maquina invente piezas.

## 28. Cosas que persisten
- **Prueba.** T1 a T5 correctos. Reescribi el algoritmo de T2: 1500 mundos al azar, hasta 8 escondidos y 3 acciones, 0 mapas mal y 0 cotas rotas.
- **Cifras.** Repetidos el exhaustivo, los gemelos y el estadistico: iguales. En el nucleo, con menos mundos: k=2 `cosas` 0,979 (4 mundos); k=4 `cosas` 0,949 contra `enteros` 0,811 (3 mundos).
- **Conocido.** Es muy cercano a Rivest y Schapire, *Diversity-Based Inference of Finite Automata*: infieren automatas de permutaciones con coste polinomico en la diversidad, que puede ser logaritmica en el numero de estados, y lo muestran con el cubo de Rubik. La diferencia que alega el autor ("se esconde el sitio, no el estado") queda por tanto muy rebajada. Lo que puede quedar propio es parar con certificado sin cota de k gracias a lugares con nombre y contenidos nuevos. Solo lei resumenes, no el articulo entero.
- **Rival que falta.** Con los cuatro lenguajes la prueba tampoco me acabo en 39 s (k=2 y k=4).
- **Limite.** El lenguaje que se enchufa no hereda la garantia de T2 y T3, y los mundos son a medida.

## 29. El mundo que no deja estarse quieto
- **Fallo en T1.** La hipotesis r cubre tambien las cosas ocultas, pero la construccion guarda la historia en una cosa oculta. La historia incluye que mando se uso, y eso solo pueden escribirlo los mandos: la alteran los K, no r.
- **Contraejemplo con r=0.** Dos mandos. Tras el primer paso se ve 0; tras el segundo, el numero del primer mando. Son gemelos, asi que el teorema da un tic compatible. Pero si ningun mando altera nada, lo visto no puede depender del mando usado.
- **Arreglo para r>=1.** K banderas ocultas: el mando a solo levanta la suya; el tic las lee, las baja y apunta la historia. Cada bandera la altera un solo mando. Programa propio, 300 mundos: 0 fallos. Con r=0 hay que exigir ademas que nada dependa de los mandos.
- **Lo demas.** T0, T2, T3, T4 y el corolario correctos. T4 es un ejemplo de dos lineas.
- **Cifras.** Repetidos el exhaustivo y la tabla de aprendizaje: iguales. El exhaustivo no podia ver el fallo de T1: solo mira tablas, no construye el mundo oculto.
- **Conocido.** El autor cita la regla de la mayoria. Falta la *regla de la pluralidad* de los instrumentos no validos (Guo y otros, 2018): agrupar los que dan el mismo valor y quedarse con el grupo mayor. Es la idea de los gemelos.
- **Utilidad.** El contrato y el examen no preguntan "que pasa si no toco". Con 60 datos gana el voto simple. Pide entradas enteras y estado sin ruido. Nada medido en la maquina.

## Lo que no hice
No repeti el teorema 4 medido de 26, el barrido de nodos de 26, los mapas de k=20 y 40 de 28 ni sus pruebas con ruido. Cada busqueda en la red fue corta: "no encontrado" no quiere decir "inedito".
