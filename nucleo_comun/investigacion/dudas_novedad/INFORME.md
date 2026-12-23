# Qué puede ser nuevo, qué es conocido y qué es conocido con otro nombre (23-12-2026)

## Respuesta
- **No puedo certificar que haya nada nuevo.** Buscar y no encontrar no lo demuestra.
- **Ventanas es el mejor candidato, pero menos original de lo que creíamos.** En 1977 Rivest ya publicó, para «todos unos», la misma regla de lectura (de derecha a izquierda), el mismo ciclo w+1 y un coste exacto en el peor caso. Hay que citarlo siempre. No he encontrado el exceso sobre el certificado, el umbral intermedio ni la fórmula con su optimalidad.
- **«Certificar al generar sin volver a sortear» es conocido con otro nombre:** *pseudodeterminismo*. Se retira de los candidatos.
- **Las 27 lecturas Walsh son un problema de códigos con nombre:** *códigos autocomplementarios*. El valor 27 puede no estar en una tabla, pero no es un problema nuevo. Además, tolerar tres cambios cuesta lo mismo que dos.
- Quedan tres candidatos pequeños: cancelar lecturas de grupo que se solapan, el ahorro de una consulta cuando no hay estrella y, solo como aplicación, el error por camino en pesos de modelos.

| Resultado | Veredicto | Antecedente o motivo |
|---|---|---|
| Ventanas, umbral intermedio: fórmula y optimalidad | **Candidato** | Sin fuente encontrada. Pariente directo: Rivest 1977 |
| Ventanas, bordes k=1 y k=w: (w−1)⌊(n+1)/(w+1)⌋ | Candidato débil | La regla y el ciclo son de Rivest; solo cambia lo que se cuenta |
| Certificado voraz desde la derecha | Conocido con otro nombre | Cubrir intervalos varias veces («hitting set» múltiple de intervalos); de manual [DEDUCIDO] |
| Q = C(f+1)+f, cota inferior y lecturas de un canal | Conocido | Pálvölgyi 2011; Dhagat, Gács y Winkler 1992 (revisión anterior) |
| Q ≤ C(f+1)+f con grupos que se solapan | **Candidato pequeño** | Cancelar parejas contrarias es la idea de Boyer y Moore, 1981. No vi repetir una lectura con solapes |
| Sin estrella se ahorra una consulta | **Candidato pequeño** | La estrella equivale a la «dimensión de enseñanza» (revisión anterior) |
| 27 lecturas Walsh | Conocido con otro nombre; valor sin localizar | Códigos lineales autocomplementarios. Tablas vistas solo hasta longitud 20 |
| 78 lecturas, 15 cambios | Método conocido, según la descripción; cifra propia | Prueba de grupo cuantitativa con errores. No tuve la demostración original |
| Estabilización en 1/(f+1) (XLIV) | Consecuencia probable de teoría conocida; valores exactos propios | Periodicidad de Gomory; instancia frente a certificado: Grossman, Komargodski y Naor 2020 |
| Error arrastrado por cada camino (WeightLab) | Principio conocido con otro nombre; **aplicación a pesos sin antecedente encontrado** | «Per-survivor processing» en telecomunicaciones; predicción por camino en voz e imagen |
| Decisiones certificadas sin volver a sortear | **Conocido con otro nombre** | Algoritmo pseudodeterminista: robusto ante entradas adaptativas |
| 26 − 2√57 y cinco niveles por signo | Cuentas propias de un diseño concreto | Correctas; no son un teorema general |
| XXXV: P + Σ⌈L/B⌉ | Prueba corta | Partir tramos en trozos; no lo presentaría como descubrimiento |
| Redondeo conjunto; redondeo entero hasta 5 canales | Conocidos | Reznik 2011; Cimpoeaş y otros 2026 (revisiones anteriores) |
| Resto de las 70 fórmulas y las nueve secciones | Como dice el inventario | Conocidas, objetivos o cuentas. No las he vuelto a buscar una por una |

*Candidato* significa solo «sin antecedente encontrado y con demostración propia».

## 1. Ventanas

### 1.1. El antecedente que faltaba [CONOCIDO, leído en el original]
[Rivest, 1977](https://people.csail.mit.edu/rivest/pubs/Riv77c.pdf), teorema 2. Para saber si una cadena de n símbolos contiene w ceros seguidos, su algoritmo lee como mucho n posiciones si n ≡ 0 o w (mod w+1), y n − (n mod (w+1)) en otro caso. El teorema 1 da la cota inferior general n−w+1 para cualquier patrón.

[He, Huang y Sun, 2018](https://arxiv.org/pdf/1712.09738) continúan esa línea para otros patrones. [Unos apuntes de 2003](https://jeffe.cs.illinois.edu/teaching/497/05-evasive.pdf) ponen como ejercicio el caso de tres unos: hay que leerlo todo si y solo si n mod 4 es 0 o 3.

### 1.2. Es la misma regla [DEMOSTRADO]
**Enunciado.** Sea k = w ≥ 1 y n ≥ w. Hasta encontrar la primera ventana de todo unos, o hasta acabar si no la hay, la regla de la derecha lee las mismas posiciones y en el mismo orden que el algoritmo de Rivest, cambiando ceros por unos.

*Prueba.* Rivest guarda r, i, j. Significan que ninguna ventana con comienzo ≤ r es todo unos y que, en la ventana [r+1, r+w], las i primeras y las j últimas posiciones son unos leídos. Las demás están sin leer, y también todo lo posterior. Al principio es cierto con r = i = j = 0. Supóngase cierto, con i+j < w:
1. La regla lee la posición sin leer más a la derecha, p = r+w−j. Rivest lee la misma.
2. Si vale 1, ambos siguen con j+1.
3. Si vale 0, toda ventana que empieza en r+1,…,p contiene p, porque p ≤ r+w. Quedan decididas sin leer nada.
4. La siguiente ventana empieza en p+1. Sus j primeras posiciones, p+1,…,r+w, son unos leídos y el resto está sin leer. Rivest pasa a r = p, i = j, j = 0: el mismo estado.

Si i+j = w, se ha encontrado la ventana y ambos se detienen. Si no caben más ventanas, también. ∎

### 1.3. El ciclo w+1 sale en una línea [DEMOSTRADO; hecho CONOCIDO]
**Enunciado.** Sea w ≥ 1. Si n ≥ w y n ≡ 0 o w (mod w+1), todo algoritmo exacto que diga si hay w unos seguidos lee las n posiciones en algún caso.

*Prueba.* Sea S(n) = Σ(−1)^(número de unos), sumando las cadenas **sin** w unos seguidos.
1. Un árbol que nunca lee las n posiciones reparte las cadenas en hojas con alguna posición libre. Cada hoja aporta 0, luego S(n) = 0.
2. Una cadena sin w unos seguidos es una lista de trozos 1ʲ0 con j < w y un trozo final 1ʲ con j < w. Si A(z) = Σ_{j<w}(−z)ʲ = (1−(−z)^w)/(1+z), entonces ΣS(n)zⁿ = A/(1−zA).
3. Como 1+z − z(1−(−z)^w) = 1 − (−z)^(w+1), la suma vale (1−(−z)^w)/(1−(−z)^(w+1)).
4. Sus coeficientes son no nulos justo cuando n ≡ 0 o w (mod w+1). ∎

**Comprobado [MEDIDO]:** la profundidad exacta y S(n) cumplen la condición en los 35 casos con w de 1 a 5 y n de w a 9. "comprueba.txt".

### 1.4. Qué queda como posible aportación
| Pieza | Rivest 1977 | Aquí |
|---|---|---|
| Pregunta | ¿Existe alguna ventana de unos? | Decidir **todas** las ventanas |
| Umbral | Solo k = w (o su simétrico) | Cualquier k |
| Se cuenta | Lecturas totales | Lecturas menos certificado de esa cadena |
| Sumando min(d, max(0, r−2)) | No aparece | Sí |

No he deducido nuestra fórmula de la suya, ni siquiera en los bordes. Tampoco he probado que sea imposible hacerlo: es la primera pregunta para un especialista.

**Otros nombres del problema** [DEDUCIDO]. Decidir todas las ventanas equivale a:
- localizar todas las apariciones del patrón 1^w con como mucho w−k diferencias, contando caracteres leídos («k-mismatch»);
- aplicar una regla de umbral a cada posición de un autómata celular;
- comprobar cada tramo de un sistema «k-within-consecutive-m-out-of-n».

Busqué también por prueba secuencial k de n, información con precio, incertidumbre explorable, cobertura de intervalos en línea y certificados. Los trabajos vistos dan costes totales, medias o cocientes; ninguno da esta diferencia exacta.

**Corrección de una cita.** "DEMOSTRACION.md" presenta arXiv 2610.10829 como «el más parecido en forma». Su [ficha](https://arxiv.org/abs/2610.10829) trata de predicción conformal con verificación parcial y no menciona ventanas. El más parecido que conozco ahora es Rivest.

**Importancia real.** Aunque fuera nueva, es una fórmula de peor *exceso*. No promete menos lecturas totales. Otro informe de esta tanda, "../ventanas_ruido/INFORME.md", muestra que leerlo todo ya queda cerca en esa medida.

## 2. Walsh: el nombre correcto
**Modelo.** Filas de ±1 tomadas de la tabla de Walsh de 2^s posiciones. Un cambio es un vector real no nulo v. Hasta f lecturas son arbitrarias. Detectar todo cambio de como mucho t posiciones equivale a que cada v dé al menos 2f+1 lecturas no nulas (criterio ya usado en L).

**Proposición [DEMOSTRADO].** Para t = 2 y para t = 3, una lista de n filas sirve si y solo si sus columnas, con el vector todo unos, generan un código binario lineal autocomplementario [n, s+1] de distancia al menos 2f+1.

*Prueba.* La posición x da en cada fila el signo χ_x. Sea D = 2f+1 ≤ n. El producto χ_xχ_y corresponde a la palabra c de x+y.
1. *Un cambio:* nunca da cero.
2. *Dos cambios a, b:* aχ_x + bχ_y se anula solo si |a| = |b|, y lo hace donde χ_xχ_y tiene un signo fijo. Quedan wt(c) o n−wt(c) lecturas no nulas. Con a y b libres se dan los dos casos. Se exige D ≤ wt(c) ≤ n−D para toda c no nula.
3. Eso equivale a que, al añadir el vector todo unos, la dimensión sea s+1 y la distancia al menos D. Las palabras nuevas son complementos, y el vector todo unos pesa n ≥ D.
4. *Tres cambios a, b, c, no nulos:* el cero exige a + b·σ + c·τ = 0, con σ = χ_xχ_y y τ = χ_xχ_z. No puede ocurrir para dos parejas (σ,τ) distintas: si cambia solo una, su coeficiente sería 0; si cambian las dos, sumando sale a = 0. Los ceros caen, pues, en filas con un mismo σ. Ya hay al menos D filas con el otro signo. ∎

**Consecuencia.** Para esta familia, tolerar tres cambios cuesta exactamente lo mismo que dos. Con s = 8 y f = 4 se pide la menor n con un código autocomplementario [n, 9, ≥9].

**Lo publicado.**
- La función d_SC(n,k), máxima distancia de estos códigos, [está estudiada](https://www.mdpi.com/2227-7390/11/24/4950). Sus tablas llegan a n = 20 (leído con herramienta que resume).
- La [tabla general de códigos](https://www.codetables.de/BKLC/BKLC.php?q=2&n=26&k=9) da distancia máxima exacta 9 para [26,9]. No sale de ahí que 26 sea imposible: falta exigir el vector todo unos.

**Intento de prueba corta, fallido [MEDIDO].** Las identidades de pesos de MacWilliams descartan 24 filas, pero no 25 ni 26: para 26 dejan 401 repartos de pesos posibles con palabras impares y 3 con todo par. Estos 3 los excluye la tabla general. La imposibilidad de 26 sigue apoyada en la enumeración y en el dato externo sobre [25,8,10].

## 3. Decisiones certificadas al generar texto
**La propiedad.** El sorteo se hace una vez. Mientras no haya fallo, cada salida coincide con la de referencia, que no depende del sorteo. Por eso los estados siguientes tampoco dependen y los riesgos se suman.

**Su nombre.** Un algoritmo *pseudodeterminista* da casi siempre la misma salida para la misma entrada. [Un artículo de 2022](https://arxiv.org/pdf/2211.05170) dice, sin tratarlo como novedad, que es automáticamente robusto ante un adversario adaptativo, porque sus salidas no revelan el sorteo. [Woodruff y Zhou, 2026](https://arxiv.org/pdf/2607.14432) lo recogen en su repaso. He leído esos pasajes, no las obras enteras.

**Prueba corta [DEMOSTRADO].** Sea z el sorteo, x₁ fija y x_{t+1} función de las salidas anteriores. Sea y*_t la salida de referencia y x*_t la entrada que resulta de ellas; no dependen de z. Si para cada entrada fija P(fallo) ≤ δ, entonces P(algún fallo en T pasos) ≤ Tδ. En efecto, en el primer fallo t todas las salidas previas son las de referencia, luego la entrada es x*_t. El suceso está contenido en la unión de los T fallos en x*_1,…,x*_T, que son fijas. ∎

Queda como aplicación concreta a la capa de salida, no como teorema nuevo.

## 4. Los demás candidatos
- **Cancelación con grupos.** [Boyer y Moore](https://www.cs.utexas.edu/~moore/best-ideas/mjrty/) ya emparejan votos contrarios (visto en el buscador). Lo propio sería que, al retirar dos lecturas solapadas y repetir una, cada canal pierde como mucho una observación. Es una idea corta que un especialista podría considerar inmediata.
- **Sin estrella.** No repetí la búsqueda completa de "../../../agentes/antecedentes_teoremas/INFORME.md". Mi búsqueda añadida tampoco encontró el recíproco. Exige f ≥ 1 y preguntas de un solo canal.
- **XLIV.** Otro informe de esta tanda, "../ventanas_certificado/INFORME.md", demuestra que la estabilización vale en general como comportamiento periódico, y la relaciona con [Gomory](https://arxiv.org/pdf/2011.01067). Con eso, lo más propio son los valores exactos y las cotas para 128, no el fenómeno.
- **78 lecturas.** Hay [trabajo cercano](https://arxiv.org/abs/2101.12653) con sumas y errores acotados, visto en el buscador. Aquí los errores son pocos pero arbitrarios. Falta la demostración original para compararla.
- **Camino con su propio error.** El principio aparece como «per-survivor processing» en [una patente de receptores](https://patents.google.com/patent/US5432821), vista en el buscador. La revisión "../../../agentes/antecedentes_codec/INFORME.md" cita también usos en voz e imagen, y no halló la versión para pesos con la matriz completa del grupo. Sería una aplicación nueva posible, no un principio nuevo, y no gana a EXL3.

## 5. Qué enseñar a un especialista
1. ¿Se deduce la fórmula de ventanas de Rivest 1977 o de la búsqueda con diferencias?
2. ¿Está tabulado el menor n con código autocomplementario [n,9,9]?
3. ¿Es conocida la cancelación con lecturas solapadas?

**Frase defendible:** «Extendemos a cualquier umbral el análisis de lectura de derecha a izquierda de Rivest (1977), midiendo el exceso sobre el certificado de cada cadena; no hemos encontrado antes esta fórmula».

## 6. Límites y pruebas
- Fue búsqueda web, no de patentes ni de bases de pago. No leí Tuza 1982, Kenyon y Yao 1990 ni Cole y otros 1995 completos.
- Las fuentes marcadas «revisión anterior» no las he vuelto a abrir.
- "comprueba.py" → "comprueba.txt": terminado. Cubre 1.3 y los repartos de pesos.
- "rivest.py" iba a comprobar 1.2 por fuerza bruta. El turno no llegó en 9 minutos y retiré mi espera: **no se ha ejecutado**. 1.2 descansa en su demostración.
- Nada de esto cambia los resultados del núcleo ni de compresión.
