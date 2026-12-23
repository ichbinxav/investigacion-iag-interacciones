# Consultas en bases de datos y analítica: cuánto hay que leer y cómo demostrarlo

## Respuesta

**Se puede dar un certificado exacto de «con esto basta» y otro de «con menos no se puede», pero el segundo demuestra también que casi no queda ahorro exacto.** En la prueba, el mejor método habitual lee el 56,7 % de los bloques, el nuestro el 55,6 % y el mínimo absoluto es el 52,5 %. La ganancia de nuestro orden de lectura es del 2,0 % de las lecturas; ni un método perfecto pasaría del 7,3 %. **Fallé dos de los cuatro criterios que escribí antes de medir.**

Lo que sí rompe ese suelo no es leer en mejor orden, sino cambiar el problema:

1. **Guardar un resumen adecuado antes.** Un cubo de 4.096 sumas (32 KB) decide el 34 % de las consultas sin leer nada y baja la media del 56,7 % al 41,3 %. Es una técnica conocida y exige saber qué columnas se van a filtrar.
2. **Aceptar un riesgo del 1 %.** No ayuda con cientos de bloques, pero sí con muchos: con 65.536 bloques iguales y margen del 10 %, basta leer el 5,5 %, frente a un mínimo exacto del 86-94 %. También es conocido (PilotDB).
3. **Que la pregunta sea una decisión con margen**, no una cifra exacta.

**Producto que cabe:** no otro motor de consultas, sino un *auditor de lecturas* para alertas, umbrales y paneles. Diría por consulta, con cifras inventadas como ejemplo: «leíste 100; bastaban 40; con menos de 37 era imposible; para bajar de ahí necesitas este resumen o aceptar este riesgo». Que alguien lo compre es CONJETURA.

## 1. Qué necesita de verdad el sistema

| Consulta | Lo que se necesita | Mínimo exacto |
|---|---|---|
| Informe con la cifra exacta | La suma completa | Todo bloque cuya aportación siga siendo incierta. No hay parada anticipada |
| Alerta, umbral, `HAVING`, «¿A supera a B?» | Un sí o un no | Hasta que el intervalo posible queda a un lado del umbral. **Es el caso estudiado** |
| Los k mayores | El conjunto, no los valores | Poda por la frontera; ya existe |
| Consulta repetida sin cambios en los datos | Nada nuevo | Cero lecturas: caché |

Hoy se usan mínimos y máximos por bloque para saltar bloques. Algunos sistemas guardan además sumas, cubos, vistas o cachés.

## 2. Qué se hace ya

- CONOCIDO, leído mediante extracción automática: **Snowflake** declara un 99,4 % menos de particiones procesadas en toda su plataforma, combinando filtros, `LIMIT`, k mayores y uniones, y llama óptima a su poda de `LIMIT` para las consultas admitidas. No trata `HAVING`. [Artículo](https://arxiv.org/html/2504.11540v2). No significa un 99,4 % menos de energía ni de factura.
- CONOCIDO, leído: **TRAPP** (Olston y Widom) ya combina intervalos guardados y lecturas exactas, elige qué leer como un problema de la mochila y, con costes iguales, lee primero los intervalos anchos. [Artículo](https://www.cs.cornell.edu/courses/cs734/2000FA/cached%20papers/ow99.pdf). Nuestro mecanismo es de esa familia: **no es nuevo**.
- CONOCIDO, leído en parte: **BitGourmet** da cotas deterministas leyendo parte de los bits. [Artículo](https://mail.vldb.org/cidrdb/papers/2020/p5-jo-cidr20.pdf).
- CONOCIDO, leído mediante extracción automática: **PilotDB** muestrea bloques con error garantizado sin modificar la base. Sus autores declaran hasta 126 veces más velocidad con error del 5 %; ese es su mejor caso. [Artículo](https://arxiv.org/html/2503.21087v1).
- CONOCIDO, leído: en **Redshift** las consultas se repiten mucho y su caché ya acierta cerca del 20 %. [Artículo](https://www.vldb.org/pvldb/vol17/p3694-saxena.pdf).
- CONOCIDO, visto solo en el buscador: certificados mínimos para uniones ([Minesweeper](https://arxiv.org/abs/1302.0914)); algoritmo óptimo por caso para los k mayores ([Fagin y otros](https://arxiv.org/abs/cs/0204046)); parada anticipada para `HAVING` con intervalos de confianza ([informe](https://arxiv.org/pdf/2008.03891.pdf)).

No encontré un producto que muestre por consulta la cota inferior de lecturas. **Eso no prueba que no exista**; la búsqueda fue corta.

## 3. Matemáticas

**Hipótesis comunes.** Pregunta: ¿S > T?, con S la suma de `v` en las filas que cumplen el filtro. S = Σ c_b, con c_b la aportación del bloque b. Antes de leer solo se sabe L_b ≤ c_b ≤ U_b. Leer b revela c_b y cuesta 1. **(I)** Los bloques no leídos pueden estar a la vez en sus extremos: no hay otra información que los relacione. Los metadatos son correctos y de la misma versión que los datos.

### 3.1 Suficiencia y mínimo exacto — DEMOSTRADO
Un conjunto leído R demuestra «sí» si y solo si Σ_R (c_b−L_b) > T−ΣL. Demuestra «no» si y solo si Σ_R (U_b−c_b) ≥ ΣU−T. El menor número de lecturas es el menor m tal que las m mayores ganancias alcanzan ese déficit (0 si ya está cubierto).

*Prueba, para «sí».* Tras leer R, el menor S posible es Σ_R c + Σ_noR L.
1. Si supera T, toda tabla compatible responde «sí»: basta.
2. Si no lo supera, por (I) existe una tabla compatible, idéntica en lo leído, con ese S ≤ T. Responde «no», así que R no basta.
3. Restando ΣL sale la condición. Entre los conjuntos de tamaño m, el de mayores ganancias maximiza la suma; si ese falla, fallan todos.

«No» es simétrico, con ≤ porque el empate es «no». ∎

Si leer cuesta distinto por bloque, el mínimo pasa a ser un problema de la mochila, difícil en general (CONOCIDO).

### 3.2 «Con menos no se puede», sin leer el resto — DEMOSTRADO
Al parar, sustituyo la ganancia desconocida de cada bloque no leído por su máximo, U_b−L_b, y repito la cuenta de 3.1. El resultado m₀ es una cota inferior.

*Prueba.* Cada ganancia real es menor o igual que la usada, luego la suma de las m mayores tampoco es mayor. Ningún conjunto de menos de m₀ bloques cubre el déficit. ∎

Si m₀ coincide con lo leído, queda probado el mínimo exacto. Si no, se conoce el hueco máximo. Vale incluso contra quien conociera los datos, pero **solo para estos metadatos, bloques enteros y riesgo cero**.

### 3.3 Las cotas por bloque — DEMOSTRADO con las hipótesis indicadas
Metadatos: n filas, suma s, mínimo m y máximo M de `v`≥0, y mínimo y máximo de cada clave filtrada. Bloque dentro del filtro: c=s. Fuera: c=0. Bloque parcial:

- U = min(s−r·m, (n−r)·M). r=2 si alguna clave se sale por los dos lados; si no, r=1.
- L = max(m, s−(n−1)·M) si solo una clave se sale y por un único lado; si no, L=0.

*Validez.* La fila del mínimo y la del máximo de una clave que se sale por ambos lados son distintas y están fuera: r=2. Si se sale por uno, hay al menos una fuera. Lo de fuera suma al menos r·m, y las n−r restantes, como mucho (n−r)·M. Si solo se sale una clave y por un lado, la fila de su otro extremo está dentro seguro: aporta al menos m, y las otras n−1 no suman más de (n−1)·M.

*Se alcanzan* si n≥3, `v` es entero o real y cada filtro admite algún valor de clave dentro del bloque. Para U: r filas ocupan los extremos de fuera y el resto va dentro. Si s−r·m ≤ (n−r)·M, las de fuera valen m y las de dentro se reparten s−r·m entre m y M; si no, las de dentro valen todas M y el resto queda fuera. Para L=0, cada extremo interior se coloca en una fila que se sale por otra clave o por el otro lado. En el caso restante, una sola fila queda dentro con el valor mínimo compatible con s. ∎

MEDIDO: 31.104 combinaciones con todas las tablas de 3 y 4 filas (dos claves, tres valores), 0 discrepancias. 400 casos de 7 bloques contra todos los subconjuntos, 0 discrepancias.

### 3.4 Límite del ahorro exacto — DEMOSTRADO
Si L=0 en todos los bloques, confirmar «sí» exige haber leído bloques que sumen **más de T**. Con T=(1−δ)S, hay que ver más de una fracción 1−δ de la suma. En una tabla barajada con bloques parecidos, ganar por un 10 % solo ahorra cerca de un 10 % de lecturas.

Si además c_b=f·U_b y los bloques son iguales, para «no» con T=(1+δ)S el ahorro máximo es δf/(1−f), salvo redondeo y mientras no pase de 1. *Prueba:* al leer una fracción ρ, hace falta ρS+(1−ρ)S/f ≤ (1+δ)S; se despeja 1−ρ. ∎

### 3.5 Nadie alcanza siempre el mínimo — DEMOSTRADO (argumento clásico)
n bloques con intervalo [0,1], T=0 y un único bloque con c=1. El mínimo a posteriori es 1. Un adversario contesta 0 hasta la última lectura de cualquier método determinista: n lecturas. Con posición uniforme, todo método sin error necesita (n+1)/2 de media. Por tanto, «mínimo» aquí significa la prueba más corta *una vez conocidos los datos*, no una promesa de encontrarla.

### 3.6 Muchas alertas a la vez — DEMOSTRADO
Elegir el mínimo de bloques que resuelve muchos grupos es NP-difícil. *Prueba:* sea cada grupo un conjunto de bloques con intervalo [0,1], c=1 y T=0; decidirlo exige leer al menos uno de sus bloques. Eso es exactamente el problema del conjunto de impacto (*hitting set*). ∎ La versión útil sería aproximada; no la he probado.

## 4. Prueba

Criterios previos: [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md). Programa: [prueba.py](prueba.py). Datos sintéticos de 1.048.576 filas, tres ordenaciones, bloques de 4.096 y 256 filas. Ajuste con la semilla 0. Examen con las semillas 1-3: 180 consultas por ordenación, cada una con dos tamaños de bloque = 1.080 casos, **no independientes entre sí**.

Porcentaje medio de bloques leídos, MEDIDO:

| Tabla / número de bloques | Poda | + sumas (B) | Parada en orden (C) | Más ancho primero (D) | **Propio (E)** | **Mínimo** | Cubo, luego D (F) | Cubo, luego E (G) | Riesgo 1 % (M) |
|---|---|---|---|---|---|---|---|---|---|
| Ordenada / 256 | 29,7 | 16,9 | 14,2 | 13,4 | **12,8** | 12,6 | 10,9 | 10,4 | 14,5 |
| Ordenada / 4.096 | 29,1 | 16,0 | 13,4 | 12,6 | **12,1** | 12,0 | 10,2 | 9,9 | 13,4 |
| Media / 256 | 82,3 | 82,3 | 69,8 | 73,4 | **69,0** | 59,0 | 54,6 | 52,5 | 75,6 |
| Media / 4.096 | 73,4 | 73,4 | 63,0 | 64,6 | **60,2** | 54,1 | 48,4 | 46,3 | 65,9 |
| Barajada / 256 | 100 | 100 | 89,9 | 89,8 | **89,8** | 89,5 | 62,1 | 62,1 | 90,0 |
| Barajada / 4.096 | 100 | 100 | 89,8 | 89,3 | **89,3** | 87,9 | 62,0 | 62,0 | 84,1 |
| **Media** | 69,1 | 64,8 | 56,7 | 57,2 | **55,6** | **52,5** | 41,3 | 40,5 | 57,3 |

| Criterio previo | Resultado |
|---|---|
| 1. Sin errores exactos; muestreo ≤1 % | **Cumple.** 0 errores; muestreo 0 de 1.080 |
| 2. E ≤ 0,80 del mejor de B, C, D | **Falla:** 0,980 |
| 3. E ≤ 1,25 del mínimo | **Cumple en la media:** 1,057. Percentil 99: 2,0; peor caso: 4,2 |
| 4. G ≤ 0,80 de F | **Falla:** 0,980 |

- **Casos perdidos:** E lee más que C en 130 casos y más que D en 101; el peor exceso sobre C es del 23 % de la tabla.
- **Certificado de mínimo:** entre los 1.018 casos con lecturas, en el 17,6 % quedó probado que no se podía leer menos. En media, la cota inferior fue 42,9 puntos frente a 55,6 leídos.
- **La mitad del método que ya existe pesa más:** la parada anticipada habitual (C) ahorra un 12,5 % de lecturas frente a poda con sumas (B). Nuestro orden añade un 2,0 %.
- **El reparto de márgenes manda.** Lo elegí yo, entre el 0,1 % y el 100 %. Con márgenes menores del 1 % casi no hay ahorro exacto. No se puede trasladar la media a un cliente.
- **Cálculo:** decidir y certificar costó unos 15 ms por caso en Python (incluye las cotas por bloque y la cota inferior), frente a unos 28 ms de recorrer toda la tabla en memoria. **En memoria no queda demostrado ahorro de tiempo.** Solo podría compensar si leer es caro. No medí disco, red, dinero ni energía.

### Exploración posterior: aceptar riesgo
Decidida después del examen; no confirma nada por sí sola. [escala.py](escala.py), bloques sintéticos homogéneos, con una estimación inicial favorable. Lecturas con margen del 10 %, respuesta «sí»:

| Bloques | Riesgo 1 % | Mínimo con riesgo cero |
|---|---|---|
| 256 | 90,2 % | 86,1 % |
| 4.096 | 87,8 % | 85,8 % |
| 65.536 | 5,5 % | 85,8 % |
| 1.048.576 | 0,34 % | 85,8 % |

Usa la cota de [Bardenet y Maillard](https://arxiv.org/pdf/1309.4029) (teorema 4.3, leído), repartiendo el riesgo entre las revisiones. **La garantía sale de elegir los bloques al azar, no de que los datos futuros se parezcan a los pasados.** Es una ventaja frente a una política aprendida. Con datos muy concentrados en pocos bloques hará falta leer mucho más. No doy certificado de minimalidad para esta versión.

## 5. Qué certificado cabe

| Certificado | Tipo | Hipótesis |
|---|---|---|
| Basta | Exacto | Metadatos correctos y misma versión de los datos |
| Con menos no se puede | Exacto, por consulta; a veces con hueco | Además: mismos metadatos, bloques enteros, sin relaciones conocidas entre bloques |
| Basta con riesgo del 1 % | Probabilístico | Bloques elegidos al azar; intervalo acotado; revisiones contadas |

El cubo **no contradice** el mínimo: añade información y cambia la hipótesis (I). Nunca se debe vender «el mínimo absoluto», sino «el mínimo con esta información».

## 6. Adaptador y encaje

- **Entrada:** versión de la tabla; n, s, m, M y extremos de clave por bloque; filtro y umbral. **Acción:** leer un bloque. **Salida:** respuesta, bloques leídos, cota inferior y versión.
- **Memoria:** unos 8 números por bloque, 64 bytes. DEDUCIDO: 1 millón de bloques, 64 MB. Con bloques de 256 filas ese gasto es grande; con bloques de miles o más, pequeño. Muchos formatos guardan mínimos y máximos, pero **no siempre la suma**: habría que crearla con una pasada y mantenerla en cada cambio.
- **Cabe** como capa junto a un motor que permita elegir bloques, o sobre ficheros por columnas. En un servicio cerrado, solo como auditor o reescribiendo consultas.
- **Lectura en paralelo:** decidir bloque a bloque puede empeorar la espera. Hay que leer en tandas y se pierde parte del ahorro; no medido.
- **Núcleo común:** el contrato encaja con `exacto=True`, pero `CORRECCIONES.md` avisa de que hoy ese modo ignora `puede_parar`. **No sirve para esto hasta arreglarlo.** Para sumas basta esta regla cerrada, sin aprendizaje.
- **No cabe** en consultas que exigen la cifra exacta, tablas pequeñas en memoria, columnas ya ordenadas por el filtro (quedan pocos bloques parciales) ni filtros con funciones opacas.

## 7. Qué compraría el cliente

Un auditor, primero sobre su registro de consultas y sin tocar producción:

1. Cuántas consultas son en realidad decisiones con umbral y con qué margen.
2. Cuánto se lee hoy, cuánto bastaba y la cota inferior.
3. Qué conviene: nada, ordenar la tabla, crear un resumen, usar caché o aceptar riesgo.

Es útil también cuando dice «aquí no queda nada». El **dinero** solo baja con las lecturas si se cobra por datos leídos, como la modalidad por consulta de [BigQuery](https://cloud.google.com/bigquery/pricing) (visto en el buscador), y si el servicio permite no leer esos bloques. En pago por capacidad hay que reducir máquinas o tiempo contratado. **Energía: no demostrado.**

## 8. Abierto

- Distribución real de márgenes y proporción de alertas: decide si hay negocio. Hace falta un registro real.
- Elegir el mejor resumen para un presupuesto de memoria: ahí está el ahorro grande, no en el orden.
- Tiempo real con almacenamiento remoto y lectura por tandas.
- Varias alertas a la vez con garantía de aproximación.
- Minimalidad cuando se acepta riesgo.

**Recomendación:** no construir un motor. Probar el auditor con un registro real y abandonar si menos de una de cada diez lecturas pertenece a decisiones con margen superior al 10 % (umbral propuesto por mí, no medido).

Archivos: [ajuste.json](ajuste.json), [examen.json](examen.json), [examen_casos.json](examen_casos.json), [escala.json](escala.json).
