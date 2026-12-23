# Telemetría y registros de grandes tecnológicas (23-12-2026)

*La carpeta se llama `refrigeracion_cpd` porque así venía en el encargo. El contenido es telemetría, no refrigeración.*

## Respuesta
**Se puede saber exactamente cuál es la mínima información, pero solo si el cliente dice antes qué va a preguntar.**

- **Pregunta fijada** («¿los errores de este minuto pasan de T?»): a cada servidor le basta enviar un contador recortado en T+1, y con menos valores distintos no se puede. Los dos certificados son exactos y están demostrados (teorema 1). Para T = 100 son 7 bits por servidor y minuto.
- **Pregunta futura desconocida** («ya veremos qué busco en los registros»): el mínimo es guardarlo todo, comprimido sin pérdida. Ahí no cabe prometer un recorte (teorema 4).
- **Callar cuando todo va bien** reduce los minutos con tráfico hasta un mínimo demostrado (teorema 2). Pero eso no siempre reduce los mensajes: hay un contraejemplo hecho a mano.

**Ahorro: no demostrado.** La prueba no se ha ejecutado: esperé los 9 minutos permitidos y no llegó el turno. No hay ninguna cifra medida en este informe. El guion y el criterio de éxito están escritos, y el guion no se ha probado ni una vez.

**Producto posible:** un auditor que lee las alarmas y paneles del cliente y dice, métrica por métrica, «con esto basta», «con menos no» o «no recortar». Lo difícil de copiar sería el certificado. El recorte en sí ya se vende.

## 1. Qué se decide, qué se usa y qué basta

| Decisión | Se usa hoy | Basta | ¿Con menos no? |
|---|---|---|---|
| ¿Salta la alarma de errores (umbral fijo)? | Un valor por serie y minuto | min(x, T+1) por servidor | **Demostrado** (T1) |
| ¿El 99 % de las peticiones baja de L (L fijo)? | Histograma o latencias | Dos contadores: total y las que pasan de L | Demostrado solo que no se puede cambiar L después (T4) |
| Lo mismo, con L elegido después | Histograma | Histograma, con respuesta «seguro» o «dudoso» | Exacto para cualquier L exige todas las frecuencias (T4) |
| ¿Por qué falló esta petición? | Registros y trazas | No se sabe antes. Guardar en el servidor y recoger al haber síntoma | No hay mínimo útil sin fijar la pregunta |
| Auditoría o ley | Registro íntegro | Todo, sin pérdida | Lo fija la norma, no las matemáticas |

## 2. Certificados

**Modelo.** n ≥ 2 servidores; el servidor i tiene un entero x_i ≥ 0. El centro debe decir exactamente si S = Σx_i > T, con T entero ≥ 0. Red sin pérdidas y servidores vivos.

### Teorema 1. Contador mínimo (DEMOSTRADO)
*Cada servidor envía un solo mensaje, sin oír a los demás. Cualquier entero ≥ 0 es posible. Entonces bastan T+2 mensajes distintos por servidor y con menos no se puede.*

- **Basta.** Se envía y_i = min(x_i, T+1). Si algún x_i > T, la suma de los y_i pasa de T y la de los x_i también. Si no, y_i = x_i para todos.
- **Con menos no.** Con menos de T+2 mensajes, dos valores a < b ≤ T+1 comparten mensaje. Como a ≤ T, otro servidor puede tener T−a y los demás 0. Con a la suma es T (no hay alarma); con b es mayor que T (la hay). El centro recibe lo mismo y falla en uno. ∎

Son ⌈log₂(T+2)⌉ bits con longitud fija. Con códigos de longitud variable o con diálogo, la media puede ser menor. Caso pequeño: T = 0 exige 2 mensajes, «cero» y «alguno».

### Teorema 2. Silencio mínimo (DEMOSTRADO)
*Se permite diálogo y que callar signifique algo. La distribución de x es conocida. Sea P(silencio) la probabilidad de que en un minuto no haya ningún mensaje. En todo método exacto:*

P(silencio) ≤ máx( A, B ), con A = máx P(x_i ≤ s_i para todo i) sobre Σs_i ≤ T, y B = máx P(x_i ≥ a_i para todo i) sobre Σa_i ≥ T+1. *La cota se alcanza.*

1. Fijados el pasado y el azar interno, mientras nadie habla cada servidor solo conoce su x_i. Por tanto calla en un conjunto R_i que depende solo de él, y hay silencio total exactamente cuando x está en R₁×…×R_n.
2. Con silencio, el centro da siempre la misma respuesta. Tiene que valer en todo ese producto.
3. Si es «no hay alarma», toda suma posible es ≤ T, también la de los máximos s_i = máx R_i. Luego Σs_i ≤ T y la probabilidad no pasa de A.
4. Si es «hay alarma», la suma de los mínimos a_i es ≥ T+1 y la probabilidad no pasa de B.
5. Promediar sobre el azar interno no supera el máximo.
6. Se alcanza: cada uno calla dentro de su margen óptimo y, si alguien habla, se pregunta a todos. ∎

Si los minutos dependen entre sí, vale con la distribución condicionada al pasado. Si los x_i son independientes, A se calcula por programación dinámica en O(n·T²), porque es maximizar Σlog F_i(s_i) con presupuesto T. Si no lo son, la cota vale, pero hallar los márgenes puede ser difícil.

**Contraejemplo: menos minutos con tráfico no es menos mensajes (DEMOSTRADO, a mano).** Dos servidores independientes con valores 0, 1, 2 y probabilidades 0,8, 0,1, 0,1; T = 2. Un valor cuesta 1 mensaje y una consulta 2.
- Márgenes óptimos (1,1): silencio 0,9² = 0,81. Si solo uno vale 2 (probabilidad 0,18), hay duda y cuesta 1+2 = 3. Si los dos (0,01), cuesta 2. Media: **0,56 mensajes**.
- «Enviar solo si no es cero»: silencio 0,8² = 0,64. Media 2·0,2 = **0,40 mensajes**.

La regla sencilla gana en mensajes y pierde en minutos con tráfico. Hay que optimizar lo que de verdad se paga.

### Teorema 3. Cuándo parar de preguntar (DEMOSTRADO)
*Sean L la suma de lo conocido y U = L + los márgenes de quienes callan y no han sido consultados. Cada valor entre 0 y s_i es posible, sin más restricciones. Se puede parar si y solo si L > T o U ≤ T.*

S está siempre entre L y U, así que basta. Si L ≤ T < U, los no consultados pueden valer todos 0 (S = L, sin alarma) o todos s_i (S = U, alarma), y lo oído es igual: parar sería fallar en uno. ∎

Es un certificado mínimo **para lo ya oído**. No dice que el orden de las preguntas sea el mejor.

### Teorema 4. Preguntas futuras (DEMOSTRADO)
*(a) Si el resumen debe responder exactamente «¿cuántos valores pasan de v?» para todo v, debe distinguir dos listas cualesquiera con frecuencias distintas. (b) Si debe responder «¿qué hay en la línea j?» para toda j, debe distinguir dos registros distintos cualesquiera.*

(a) La frecuencia de v es la cuenta sobre v−1 menos la cuenta sobre v; si dos listas difieren, alguna cuenta difiere. (b) Dos registros distintos difieren en alguna línea. En ambos casos el mismo resumen obligaría a una respuesta falsa. ∎

**Tamaños (DEDUCIDO).** Para 10.000 latencias con 1.000 valores posibles:
- todas las frecuencias, en el peor caso: log₂ C(10.999, 999) ≈ 4.825 bits, unos **603 bytes**;
- las latencias en orden, sin comprimir, a 10 bits: **12.500 bytes**;
- un umbral fijado de antemano: dos contadores, **unos pocos bytes**.

La diferencia es el precio de no declarar la pregunta. No es ahorro frente al mercado, que ya usa histogramas y contadores.

## 3. Lo que rompe la promesa fácil
- **Un servidor muerto también calla (DEMOSTRADO).** «Sano y callado» y «caído» producen lo mismo: nada. Hace falta un latido periódico; entre latidos, el certificado solo vale si el servidor vive.
- **Los paquetes casi no bajan (DEDUCIDO).** Un agente manda muchas métricas juntas. Si cada una calla el 99 % de los minutos y fueran 1.000 independientes, todas callarían a la vez con probabilidad 0,99¹⁰⁰⁰ ≈ 0,00004. Con latido cada minuto, los paquetes no bajan nada: solo bajan bits dentro del paquete.
- **Esos bits ya son pocos (DEDUCIDO a partir de una cifra ajena).** Gorilla declara 1,37 bytes por punto. Con 100 servidores, el ahorro máximo por métrica es 1.096 bits por minuto. Si cada consulta gasta 655 bits (dos cabeceras de 40 bytes más 15 bits, mi supuesto), con **1,7 consultas por minuto de media ya se pierde**.
- **Sumar por el camino es un rival muy fuerte.** Si un nodo intermedio suma 100 servidores y solo se usa la suma, el tramo siguiente lleva 1 valor en vez de 100, sin nada nuestro. **Este rival falta en el guion** y hay que añadirlo antes de afirmar un ahorro.
- **Bits no son dinero ni energía.** Los servidores siguen encendidos. El dinero solo baja si la factura cuenta series, bytes o consultas. No doy vatios.

## 4. Qué se hace ya (CONOCIDO)

| Idea | Quién | Leído |
|---|---|---|
| Umbrales locales y callar | [Keralapura, Cormode y Ramamirtham, 2006](https://www.cs.ox.ac.uk/people/graham.cormode/pubs/html/CormodeKeralapuraRamimirtham06.html): mezcla óptima de dos estrategias de umbral fijo | Resumen, mediante extracto automático |
| Cotas de comunicación para vigilar sumas | [Cormode, Muthukrishnan y Yi, 2008](https://home.cse.ust.hk/~yike/soda08.pdf) | Resumen y parte de la introducción |
| Umbrales con holgura | [Patente «Efficient constraint monitoring using adaptive thresholds»](https://patents.justia.com/patent/20090077156) | Solo en el buscador |
| Series comprimidas, 1,37 bytes por punto | [Gorilla, Facebook, 2015](https://blog.acolyer.org/2016/05/03/gorilla-a-fast-scalable-in-memory-time-series-database/) | La página confirma «12 veces menos»; el 1,37, solo en el buscador |
| Histogramas que se suman, con error relativo garantizado | [DDSketch, Datadog, 2019](https://arxiv.org/abs/1908.10693) | Resumen |
| Registros comprimidos en los que se puede buscar; 169 veces menos, según la empresa | [CLP en Uber](https://www.uber.com/blog/reducing-logging-cost-by-two-orders-of-magnitude-using-clp) | Solo en el buscador |
| Guardar trazas y recogerlas al haber síntoma | [Hindsight, 2023](https://arxiv.org/abs/2202.05769) | Resumen |
| Agregar métricas poco usadas; 35 % menos de coste de métricas de media, según el vendedor | [Grafana Adaptive Metrics](https://grafana.com/blog/why-companies-choose-adaptive-metrics-and-how-they-save-time-and-a-lot-of-money/) | Página, mediante extracto automático |

Las demostraciones 1, 2 y 4 usan argumentos estándar de complejidad de comunicación. **No afirmo que sean nuevas.** Hay una patente cercana: antes de vender la parte del silencio, debe mirarla un especialista.

## 5. Cuánto queda
- **Poco:** comprimir mejor métricas o registros, y agregar lo que nadie usa. Ya hay productos fuertes.
- **Puede quedar (CONJETURA):**
  1. Demostrar que un recorte no cambia ninguna alarma declarada. No he encontrado que Grafana lo certifique, pero he leído muy poco.
  2. Repartir márgenes entre muchas alarmas que comparten métricas.
  3. Consultas que respondan «seguro» o «dudoso» y solo en la duda bajen al dato crudo.
- **No se puede:** garantizar respuestas exactas a preguntas no declaradas con menos que los datos completos comprimidos.

## 6. Adaptador, aparato y cliente
- **Adaptador al núcleo.** Estado: valores oídos y márgenes. Acciones: consultar a un servidor, con su coste. `puede_parar`: el teorema 3, con `exacto = True`. **Hoy no funcionaría:** según `CORRECCIONES.md`, el núcleo ignora `puede_parar` en modo exacto. Los márgenes se calculan fuera.
- **Aparato.** En el servidor, por alarma: un contador, un margen y una comparación (DEDUCIDO). Debería caber en un agente de telemetría, sin comprobar en ninguno. Los márgenes se calculan aparte: con n = 100 y T = 600, unos 36 millones de operaciones sencillas.
- **Qué compraría el cliente.** Primero, una auditoría de solo lectura: entran las reglas de alarma, los paneles y el uso; sale la lista de qué basta. Después, un complemento para su recolector, con retención local corta para investigar averías.
- **Qué pagaría.** Menos series y bytes facturados sin perder ninguna alarma declarada. Hay que medirlo con sus datos y contra lo que ya use.

## 7. La prueba pendiente
- [Criterio](CRITERIO.md), escrito antes: 0 errores y al menos un 20 % menos que el rival más barato en los tres umbrales; entre 0 y 20 %, empate.
- [Guion](prueba.py): 100 servidores sintéticos, una semana de ajuste, otra de examen y otra con un 50 % más de tráfico. Rivales: enviar todo, solo cambios, solo no ceros y márgenes locales ajustados. También compara el teorema 2 con todos los productos posibles en casos de 3 servidores y mide crudo, histograma y contador.
- Se lanza con [lanza.sh](lanza.sh). Hice un intento, a las 10:53, y caducó en la cola. Después reduje de 7 a 5 los presupuestos probados para caber en 30 segundos, sin haber visto ningún resultado.
- **Aunque ganara, serían datos inventados.** El dato que decide es una semana real de un cliente.
