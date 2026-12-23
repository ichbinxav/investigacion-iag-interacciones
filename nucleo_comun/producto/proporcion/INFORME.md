# El certificado como objeto: qué se entrega, cómo se comprueba y qué promete (23-12-2026)

## Respuesta
**Se puede entregar, y hay un prototipo que funciona.** El cliente pone un archivo con su problema y recibe otro con el certificado. Dos verificadores escritos aparte (Python, 100 líneas; JavaScript, 72) lo comprueban sin fiarse de quien lo fabricó.

El certificado lleva dos afirmaciones separadas:

| | Qué dice | Certeza |
|---|---|---|
| **BASTA** | Con estas lecturas, la respuesta es la misma valga lo que valga lo no leído | Exacta |
| **SUELO L** | Con estos datos, nadie puede *probar* esa respuesta gastando menos de L, ni sabiéndola de antemano | Exacta. Es un límite inferior y casi nunca coincide con lo leído |

- Si lo leído Q es igual a L, queda probado que es el mínimo. Si no, el hueco Q−L se enseña al cliente. **En ninguna de las 150 imágenes ni de las 9 series de ventanas probadas Q llegó a ser igual a L.** «Certificado de que no hace falta más» es posible como formato, pero hoy sería falso ponerlo como lema.
- Vale para problemas que se escriben como **sumas con pesos comparadas con umbrales, sobre valores enteros con rango conocido**: alarmas, recuentos, ventanas, clasificadores lineales. Para lo demás hay un segundo tipo, **con riesgo**, basado en una muestra. No vale para «todo».
- **No ahorra cálculo.** Comprobar 2.000 posiciones tarda unos 40-90 ms y recalcular la respuesta con todos los datos, unos 0,05 ms. Solo tiene sentido si lo caro es medir, leer o transmitir, o si hay que rendir cuentas.
- **No prueba que el sensor diga la verdad.** Una lectura inventada pero coherente se acepta. Solo se detecta si los datos estaban sellados de antemano, y el sello pesa.

## 1. Qué archivos hay
| Archivo | Quién lo pone | Contenido |
|---|---|---|
| `problema.json` | **El cliente** | Número de datos, rango de cada uno, coste de cada lectura, regla que hay que decidir. Opcional: huella de los datos sellados |
| `certificado.json` | El proveedor | Huella SHA-256 del problema, respuesta, lecturas `[posición, valor]`, suelo L y los pesos que lo prueban |
| Verificador | Un tercero, o el propio cliente | Dice ACEPTADO, con Q y L, o RECHAZADO, con el motivo |

Que el problema lo ponga el cliente es esencial: si lo escribe el proveedor, puede certificar una pregunta más fácil. Todo son enteros, así que no hay redondeos.

Prueba rápida, desde esta carpeta: `python3 verificador.py ejemplos/digitos_problema.json ejemplos/digitos_certificado.json` (o `node verificador.js …`).

**Faltan para un producto:** firma digital y fecha, registro público de certificados emitidos, formato binario, límites contra archivos maliciosos y un verificador hecho por alguien ajeno.

## 2. Por qué es correcto [DEMOSTRADO]
**Hipótesis.**
- Hay n datos enteros. Cada x_i está en [l_i, h_i] y puede tomar cualquier valor de ese rango, sea cual sea el de los demás.
- Leer i cuesta c_i, un entero ≥ 1, y revela x_i entero y sin error. No hay otra forma de obtener información.
- La respuesta es una lista de decisiones «Σ w_i x_i ≥ t» o «< t», con pesos enteros. «Gana la clase c» se escribe como una comparación con cada rival.

**Preparación.** Cambiando signos, cada decisión j queda como Σ w_ji x_i ≥ t_j (Σ < t equivale a −Σ ≥ 1−t). Sea m_ji el menor valor de w_ji x_i en su rango. Se definen a_ji = w_ji x_i − m_ji ≥ 0, lo que aporta leer i, y b_j = t_j − Σ_i m_ji.

**Lema (basta).** Leer el conjunto S prueba la respuesta si y solo si Σ_{i∈S} a_ji ≥ b_j para todo j.
*Prueba.* Fijado S, el menor valor posible de la suma j es Σ_{S} w_ji x_i + Σ_{fuera de S} m_ji. Se alcanza, porque los no leídos pueden ponerse en su peor extremo. La decisión es segura si y solo si ese mínimo es ≥ t_j. Restando Σ_i m_ji sale la condición. ∎

**Teorema (suelo).** Sean R lo leído y â_ji = a_ji si i ∈ R, y el mayor valor posible, |w_ji|(h_i−l_i), si no. Para cualesquiera pesos y_j ≥ 0, sea

> V(y) = Σ_j b_j y_j − Σ_i max(0, Σ_j â_ji y_j − c_i).

Entonces, valga lo que valga lo no leído, todo conjunto S que pruebe la respuesta cuesta al menos V(y); y, como los costes son enteros, al menos ⌈V(y)⌉.

*Prueba.*
1. Por el Lema, Σ_{i∈S} a_ji ≥ b_j. Como a ≤ â, también Σ_{i∈S} â_ji ≥ b_j.
2. Se multiplica por y_j ≥ 0 y se suma en j. Con s_i = Σ_j â_ji y_j ≥ 0 queda Σ_{i∈S} s_i ≥ Σ_j b_j y_j.
3. Pero s_i ≤ c_i + max(0, s_i−c_i). Luego Σ_{i∈S} s_i ≤ coste(S) + Σ_i max(0, s_i−c_i). Se despeja coste(S). ∎

**Consecuencias.**
- Vale para cualquier procedimiento que no falle nunca, adaptativo o al azar: al parar, lo que ha leído tiene que ser una prueba.
- Unos pesos y malos solo dan un suelo más flojo, nunca uno falso. Por eso el fabricante puede usar coma flotante y el verificador no.
- Comprobar cuesta un número de operaciones proporcional a los pesos no nulos de las reglas.

**Caso a mano.** Tres bits, regla «al menos dos unos», leídos x₁=x₂=1. a = 1 en los dos leídos, â = 1 en el tercero, b = 2. Con y = 1, V = 2 − 0 = 2. Q = L = 2: mínimo probado.

Es dualidad débil de programación lineal, CONOCIDA; aquí se aplica a las lecturas y se tapa lo no leído con su máximo. No digo que sea nuevo. Antecedentes:
- La idea de «respuesta más testigo más comprobador» son los *certifying algorithms* ([McConnell y otros, 2011](https://people.mpi-inf.mpg.de/~mehlhorn/ftp/UVMSept2014.pdf); visto solo en el buscador).
- [VIPR](https://www.arxiv.org/abs/1611.08832) es un formato de certificado para optimización entera con comprobador aparte (leído el resumen).
- Para clasificadores lineales ya se calculan [conjuntos suficientes en los que no sobra ningún dato](https://arxiv.org/abs/2008.05803) en tiempo casi lineal (leído el resumen). «No sobra ninguno» es más débil que «no hay otro más barato».

## 3. Hasta dónde llega «con menos no se puede»
| Nivel | Afirmación | ¿Se puede dar? |
|---|---|---|
| 1 | No sobra ninguna de estas lecturas | Sí, barato. Promete poco |
| 2 | Con estos datos, ninguna prueba cuesta menos de L | **Sí: es el SUELO de este prototipo** |
| 3 | Ningún método gasta menos en el peor caso | Solo problema a problema, con un teorema. El proyecto lo tiene para el *exceso* en ventanas |
| 4 | Ningún método gasta menos de media | Exige conocer la distribución de los datos. No incluido |
| 5 | Mínima energía o mínimo coste del aparato | **No.** Depende de la máquina, no de la información |

Límites que no se arreglan con más ingeniería:
- **El mínimo exacto es NP-difícil en general** [DEMOSTRADO]. Si todos los datos valen 1 y cada regla es «hay algún uno en este grupo», las pruebas más baratas son las soluciones de *cobertura de conjuntos* (cada dato es un conjunto y cada regla, un elemento que cubrir), que es NP-difícil [CONOCIDO]. El suelo siempre es comprobable; que toque el mínimo, no.
- **El suelo compara con quien ya sabe la respuesta.** Parte del hueco Q−L es el precio inevitable de descubrirla, y el certificado no separa esa parte de lo que es culpa del método.
- **Si los datos están relacionados entre sí, el suelo deja de valer.** Un modelo físico correcto, o un sensor que mida una suma de golpe, puede bajar de L sin contradecir el teorema. BASTA sigue siendo válido mientras se respeten los rangos.
- **Redes neuronales profundas:** la regla no es lineal en la entrada. El formato cubre como mucho la última capa, no el modelo entero. Para el resto queda el tipo con riesgo.

## 4. El certificado con riesgo
Para «el método barato coincide con la referencia salvo en un r % de los casos» [DEMOSTRADO, prueba binomial conocida].

**Hipótesis.** Lote fijo de N casos y método congelado. Muestra de n casos, con n fijado antes, sorteada con repetición por una semilla posterior a la congelación (se trata SHA-256 como azar perfecto). La marca acierto/fallo es verdadera.

- **Basta:** sea p₁ = (⌊rN⌋+1)/N el menor riesgo que incumple. Se acepta si, con riesgo p₁, ver como mucho los fallos vistos tiene probabilidad ≤ δ. Un lote que incumple pasa con probabilidad ≤ δ.
- **Suelo de muestra:** sin ningún fallo visto, esa probabilidad es (1−p₁)ⁿ. Una regla sin azar que aceptase con (1−p₁)ⁿ > δ aprobaría lotes malos con probabilidad mayor que δ. Para r = 1 % y δ = 5 %, con N = 100.000: **298 casos revisados como mínimo**.

El verificador recalcula el sorteo, así que no se pueden elegir los casos cómodos. **No ve** tres trampas: marcas falsas, una semilla escogida a conveniencia y repetir el examen hasta aprobar. Hacen falta una semilla pública posterior y un registro de todos los intentos. Tampoco dice nada de casos futuros distintos del lote.

## 5. Pruebas
El criterio se escribió antes: [CRITERIO.md](CRITERIO.md). Todo es MEDIDO.

| Criterio | Resultado |
|---|---|
| Ningún aceptado falso | **0 de 1.644 aceptados** (4.800 certificados, buenos y manipulados, contrastados enumerando todos los estados). Los 600 legítimos se aceptan |
| Los dos verificadores coinciden | **4.966 de 4.966**, más los cuatro ejemplos guardados. De las nueve ventanas de 2.000, JavaScript solo ha visto la del ejemplo |
| Ataques | 9 de 10 rechazados. El que pasa es la lectura inventada coherente sin sello, como se esperaba |
| Comprobar 2.000 posiciones en < 1 s | 41-93 ms en Python |
| Mediana de L/Q ≥ 0,8 en ventanas | 0,917. **Pero en p = 0,5 baja a 0,54** |

**Problemas pequeños:** el suelo fue el mejor que se podía afirmar en 350 de 600. En los demás era correcto, pero más bajo de lo posible.

**Ventanas** (datos sintéticos, 2.000 bits, ancho 20, umbral 5, tres series por fila):

| Proporción de unos | Leído, regla de la derecha | Leído, izquierda a derecha | Suelo L |
|---|---|---|---|
| 0,05 | 1.694-1.721 | 1.996 | 1.616-1.625 |
| 0,25 | 1.827-1.854 | 1.994-1.999 | 1.657-1.749 |
| 0,50 | 966-1.026 | 1.989-1.990 | 532-549 |

- Con p = 0,05 el suelo dice algo comercialmente útil y desagradable: **ningún método exacto puede ahorrar más del 19,2 % de lecturas** en esas series. Sirve para decir «aquí no hay negocio» antes de gastar.
- En las nueve series, L salió igual que el mínimo calculado conociendo todos los datos. Que sea siempre así con esta regla es CONJETURA.

**Dígitos de scikit-learn** (clasificador lineal, 900 imágenes de ajuste y 150 de examen, 64 píxeles):
- Píxeles leídos para probar *exactamente* la misma clase que el modelo completo: 33,5 de media. El rival con orden fijo y la misma parada exacta lee 37,2. Son un **10 % menos de lecturas**; se pierde en 4 imágenes de 150.
- Suelo medio 25,6; mediana de L/Q, 0,767. Ningún método exacto bajaría de ahí, de media, con este modelo y estas imágenes.
- El certificado asegura que se coincide con el modelo, no que el modelo acierte (acierta el 96,4 %).

## 6. Lo que pesa el certificado
| Caso | Certificado | Datos completos |
|---|---|---|
| Ventanas, 2.000 bits | 12.285-21.243 B | 250 B |
| Una imagen de dígitos | 512 B de media | 64 B (un byte por píxel) |
| La misma, con datos sellados | 17.741 B | 64 B |

**Enviado así, el certificado destruye el ahorro de transmisión en datos pequeños.** Tres salidas [DEDUCIDO]:
1. **No enviar las posiciones.** Si la regla de lectura es pública y sin azar, bastan los valores en orden. El receptor repite la regla y sabe qué posición es cada uno. En ventanas serían Q bits, sin sobrecoste.
2. **No enviar el suelo.** Solo depende del problema y de lo leído: lo calcula el receptor cuando quiera. El aparato no gasta nada en él.
3. **Sellar solo bloques grandes.** Una prueba de origen cuesta 32 bytes por nivel más 16 de sal. Con un millón de bloques son 656 B: el 1 % de un bloque de 64 KB, pero diez veces uno de 64 B. Además, sellar exige haber leído todo una vez, así que sirve para datos guardados y no para un sensor que quiere medir menos.

## 7. Qué comprar con esto, y qué no
| Cliente | Certificado que encaja | Aviso |
|---|---|---|
| Sensores y alarmas por umbral | Exacto. El aparato manda solo los valores | Rangos reales y sensor firmado; el ruido no está cubierto |
| Bases de datos, archivos | Exacto, sellado por bloques | Solo recuentos, sumas y umbrales |
| Cámaras | Exacto solo para reglas lineales; si hay red neuronal, con riesgo | |
| Empresas de IA | Con riesgo, sobre un lote cerrado | Mínimo de unos 300 casos revisados por cada promesa del 1 % |
| Luces, motores, bombas | Solo para la decisión (encender o no) | El certificado no dice nada de la energía física |

**Texto que se puede firmar hoy:** «Para el problema de huella H, estas lecturas bastan para la respuesta R, supuesto que son verdaderas y están en rango. Ninguna prueba de R cuesta menos de L en las unidades del problema, si los datos son independientes entre sí. Se han gastado Q».

**Texto que no se puede firmar:** «es el mínimo posible» (salvo Q = L), «ahorra un X % de energía», «el sistema es correcto» o «seguirá funcionando mañana».

## 8. Qué se ejecutó y qué falta
- La cola tardó: el primer intento caducó sin plaza y el segundo se cortó a los 30 s tras las ventanas ([resultados_intento1.txt](resultados_intento1.txt)). Se dividió en etapas sin cambiar semillas: [fuerza](resultados_fuerza.txt) y [resto](resultados_resto.txt) terminaron. La repetición de ventanas no consiguió turno; está lista con `./corre.sh ventanas`.
- Antes de obtener ningún resultado se corrigió el guion del ataque «lectura inventada» para que quitase también el suelo.
- Los tiempos son de una máquina compartida y con poca batería: solo orientan.
- Los dos verificadores los ha escrito el mismo autor. No comparten código, pero sí podrían compartir un error de planteamiento; la fuerza bruta cubre eso en problemas de cinco datos.
- **Abierto:** demostrar o tumbar la conjetura de las ventanas; suelo que incluya el precio de descubrir; lecturas con ruido; lecturas parciales (unos pocos bits de un valor).

Archivos: [verificador.py](verificador.py), [verificador.js](verificador.js), [productor.py](productor.py), [pruebas.py](pruebas.py), [ejemplos](ejemplos/).
