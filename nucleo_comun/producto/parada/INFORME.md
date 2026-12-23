# Cuándo volver a medir, con certificado (23-12-2026)

## Respuesta
**Sí hay certificado de que lo último medido sigue bastando. También se puede calcular en marcha cuántas lecturas eran inevitables, pero ese segundo certificado cuesta lecturas.**

El caso estudiado es una pregunta sobre un grupo: «¿están bien al menos K de n sensores?». Incluye «¿alguno está bien?» (K=1) y «¿están todos bien?» (K=n).

- **Basta (exacto).** Cada lectura caduca cuando la física permite que cambie el estado. Mientras K lecturas buenas, o n−K+1 malas, sigan vigentes, no hace falta medir.
- **Con menos no se puede (exacto, pero con margen).** El método calcula una cota L usando solo sus propias lecturas. Nadie, ni conociendo el futuro, puede bajar de L. El método nunca gasta más de M = max(K, n−K+1) veces L.
- **Ese factor M no se puede mejorar en general** con reglas sin azar. Con azar (demostrado para K=1), como mucho se reduce a cerca de la mitad.
- **Ahorro frente al mejor rival ajustado: no demostrado.** El rival usa la misma caducidad y pregunta primero al sensor más prometedor. Nuestro método con cota leyó entre un 11 % y un 69 % más. Una mezcla posterior quedó entre un 11 % menos y un 5 % más, con una garantía más floja.
- **Frente a vigilar cada sensor por separado** (cada uno con su fecha límite óptima), preguntar solo por el grupo quitó entre un 41 % y un 93 % de las **lecturas**, en señales sintéticas. Eso viene de hacer la pregunta correcta, y el rival también puede hacerlo.
- No son ahorros de energía, mensajes ni dinero.

**Qué vendería:** un contador que diga «usaste Q lecturas; al menos L eran inevitables; tu recorte máximo posible es 1−L/Q». Solo vale con cotas de cambio ciertas, lecturas exactas y sensores independientes.

## 1. Hipótesis
- H1. Tiempo discreto. El sensor i está en un estado x_i(t), y leerlo da x_i(t) exacto con coste c_i > 0.
- H2. Se conoce qué valores puede tomar cada sensor después de un tiempo dado partiendo del valor leído (por ejemplo, cambio máximo por paso). Eso depende solo del último valor y del tiempo pasado.
- H3. Los sensores son independientes en este sentido: cualquier combinación de evoluciones permitidas es posible.
- H4. Hay que contestar bien en todos los instantes, sin riesgo, usando lecturas hechas hasta ese momento. Todo empieza sin leer.

Una lectura está *vigente* en t si todos los valores aún posibles tienen el mismo estado (bueno o malo). OPT es el coste mínimo de una estrategia que conoce toda la señal, pero que debe tener en cada instante lecturas que prueben la respuesta.

## 2. Teoremas (DEMOSTRADO)

**Lema 1. Una lectura posterior nunca informa menos.** Sean s ≤ r ≤ t. Todo valor alcanzable en t desde x_i(r) también lo es desde x_i(s), porque la señal real pasa por x_i(r). Luego, si la lectura de r no está vigente en t, la de s tampoco. ∎

**Teorema 1 (basta).** La respuesta está probada en t si y solo si hay al menos K sensores buenos vigentes o al menos n−K+1 malos vigentes.
*Prueba.* Si los hay, la respuesta es clara. Si no, los no vigentes pueden ser todos buenos o todos malos (H3). Con todos buenos hay ≥ K buenos; con todos malos, < K. Caben las dos respuestas. ∎

**El método.** Cada sensor tiene un saldo, que empieza en c_i. Mientras la respuesta no esté probada:
1. U = sensores no vigentes; p = K − buenos vigentes; q = n−K+1 − malos vigentes. Entonces p, q ≥ 1 y |U| = p+q−1.
2. Se resta a todos los saldos de U el menor de ellos, y.
3. Se lee un sensor de U con saldo cero, **el que se quiera** (aquí cabe cualquier pronóstico, también uno aprendido). Su saldo vuelve a c_i.

Al quedar probada la respuesta, cada resta de ese instante suma y·p a L si es «sí», o y·q si es «no».

**Teorema 2 (con menos no se puede, y a qué distancia estamos).** L ≤ OPT ≤ Q ≤ M·L, con M = max(K, n−K+1).

*L ≤ OPT.*
1. Tomemos una resta hecha en t y supongamos que la respuesta es «sí». Cualquier estrategia correcta tiene en t al menos K buenos vigentes (Teorema 1). Como mucho K−p están entre nuestros vigentes, y ninguno entre nuestros malos vigentes. Luego tiene al menos p en U.
2. Sea i ∈ U y r_i nuestra última lectura suya. No está vigente, así que por el Lema 1 la estrategia necesita una lectura de i en (r_i, t]. En total, al menos p lecturas en esos huecos. Con «no» es igual, con q.
3. Una lectura (i,s) de la estrategia solo cuenta en restas hechas entre dos lecturas nuestras consecutivas de i. Esas restas suman como mucho c_i, porque el saldo no baja de cero.
4. Se suman todas las restas: L ≤ Σ (y · lecturas de la estrategia en sus huecos) ≤ Σ c_i por cada lectura = su coste.

*Q ≤ M·L.* Cada lectura nuestra de coste c_i la pagan las restas hechas a i desde su lectura anterior, que suman justo c_i. Así, Q ≤ Σ y·|U|. Además |U| = p+q−1 ≤ q·p ≤ (n−K+1)·p, y también |U| ≤ p·q ≤ K·q. ∎

**Consecuencias.**
- **«Todos bien» y la respuesta siempre es «sí»:** p = |U|, así que Q = L = OPT. No hay margen de mejora. También ocurre con «ninguno mal» y equivalentes.
- **L vale para cualquier política de lectura**, no solo para la nuestra: el paso 3 solo pide no gastar saldo que no hay. Sirve para auditar otra política leyendo su registro. Lo que se pierde fuera del método es el factor M.
- **Pregunta cualquiera, no solo K de n:** leer todo cada vez que la respuesta deja de estar probada cuesta como mucho Σc_i/min c_i veces OPT. Tras leer todo se sabe al menos tanto como cualquiera; si más tarde no basta, cualquier estrategia ha tenido que leer algo entre medias.

**Teorema 3 (el factor no baja).** Si los sensores pueden tener velocidades distintas, ninguna regla sin azar garantiza un factor menor que M. Para K=1 basta con velocidades iguales, y ahí ninguna regla con azar baja de (n+1)/2.
*Prueba para K=1.* Valores enteros, «bueno» si x ≥ 1, cambio máximo 1 por paso, fases de H pasos.
1. Al empezar cada fase hay un ganador en H y el resto está en 0. Durante la fase el ganador baja hasta 0 y el siguiente sube hasta H; si repite, se queda en H. Siempre hay alguno bueno.
2. Toda lectura anterior a la fase ha caducado al acabar esta: con valor máximo H dura H−1 pasos más. Al final de la fase solo el nuevo ganador está bien, así que hay que haberlo leído durante ella.
3. *Sin azar:* el rival nombra ganador al último sensor que la regla lea en la fase. Las respuestas dadas antes siguen siendo coherentes. La regla hace ≥ n lecturas por fase; OPT hace una, al ganador, cuando empieza su turno.
4. *Con azar:* ganador uniforme e independiente en cada fase. Dar con él exige de media ≥ (n+1)/2 lecturas distintas. Por el principio de Yao, la cota vale para el peor caso.

*Para otro K:* se añaden K−1 sensores que no cambian nunca y son buenos. Se leen una vez y quedan n−K+1 en juego. Cambiando bueno por malo sale el factor K. ∎

**Teorema 4 (probar el mínimo cuesta lecturas).** K=1, valores entre −H y H, cambio máximo 1. Si un registro tiene a un sensor j sin leer desde 2H pasos antes de un tramo hasta 2H después, ninguna cota válida deducida solo del registro puede exigir más de ⌈longitud/H⌉ lecturas en ese tramo.
*Prueba.* Es compatible con el registro que j suba a H antes del tramo, siga ahí y vuelva después a donde haga falta. Entonces basta con leer j cada H pasos. ∎
Así, una política que lee mucho a su favorito puede ser buena, pero **no puede demostrarlo** sin mirar a los demás.

**Mezcla.** Se permiten lecturas libres mientras su coste no pase de β·Σy|U| + n. Entonces Q ≤ (1+β)·M·L + n + max c_i. Sale de sumar las lecturas pagadas (≤ Σy|U| ≤ M·L) y las libres.

## 3. Pruebas (MEDIDO, señales sintéticas)
Criterio escrito antes en [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md).

**Casos pequeños** (n ≤ 3, OPT exacto): 260 señales, 520 pruebas, 0 fallos de las desigualdades. L = OPT en 140 de 260. La mezcla: 360 pruebas, 0 fallos.

**Señal adversaria al azar** (60 fases): cociente Q/OPT ≥ 2,55 con n=4 y ≥ 4,50 con n=8; la teoría dice 2,5 y 4,5. El factor n sin azar está demostrado, no medido: en `prueba.py` esa parte es solo una cuenta.

**Examen** (n=8, 1.500 pasos, 10 semillas; lecturas totales). Leer todo siempre serían 120.000.

| Señal, K | Con cota | Libre (mejor rival) | Cada sensor por separado | Leer todo al caducar | L/Q con cota |
|---|---|---|---|---|---|
| Errática, 1 | 2.682 | **1.583** | 20.068 | 8.736 | 0,21 |
| Errática, 4 | 13.096 | **10.188** | 20.068 | 33.240 | 0,56 |
| Errática, 8 | 2.498 | **1.494** | 20.068 | 7.952 | 0,18 |
| Persistente, 1 | 2.110 | **1.820** | 15.612 | 7.176 | 0,20 |
| Persistente, 4 | 10.249 | **8.904** | 15.612 | 27.632 | 0,57 |
| Persistente, 8 | 2.021 | **1.813** | 15.612 | 6.864 | 0,20 |

- **Criterio de ahorro (10 % menos que el mejor rival): no cumplido.** Se pierde en los seis casos.
- **Criterio de certificado (L/Q ≥ 0,5): cumplido solo con K=4.** Con K=1 y K=8, L deja un margen de unas 5 veces.
- La cota sacada del registro de la política libre es mucho peor (L/Q entre 0,02 y 0,20), como avisa el Teorema 4.
- El periodo fijo sin fallos, elegido viendo el examen, necesitó entre 13.872 y 120.000 lecturas.

**Mezcla, ideada tras ver lo anterior** (semillas nuevas, sin ajustar λ):

| Señal, K | Libre | β=0 | β=1 | β=3 |
|---|---|---|---|---|
| Errática, 1 | 1.880 | 3.042 | 1.887 | 1.681 |
| Errática, 4 | 11.198 | 14.798 | 12.713 | 11.753 |
| Persistente, 1 | 1.913 | 2.230 | 1.829 | 1.860 |
| Persistente, 4 | 8.870 | 10.149 | 9.060 | 8.720 |

Con β=3 cumple su criterio (como mucho un 10 % más que el libre). Gana algo en tres casos y pierde un 5 % en otro: es un empate práctico, no un ahorro.

## 4. Dónde se rompe
Contraejemplos, todos DEMOSTRADO. Solo el primero se ejecutó; los demás se comprueban a mano.
- **Sensores ligados.** Dos sensores siempre iguales, K=2: el método da L=2, pero quien conozca el vínculo lee uno. El «basta» sigue siendo cierto; el «con menos no» deja de serlo.
- **Ruido.** Error ±1, estado fijo, n=2, K=1. El sensor 2 vale 2. Leído en t=0 da 3 y prueba «bueno» para siempre: OPT=1. Si el método lee el 1 en t=0 (caduca al paso siguiente) y el 2 en t=1, que da 1, queda en duda y L llega a 2. Falla el Lema 1. El «basta» se arregla con margen; el mínimo no.
- **Cota de cambio falsa.** Se lee 5, el método confía cinco instantes y el sensor cae a 0 al siguiente. Respuesta falsa sin aviso. Las lecturas pueden desmentir la cota, nunca confirmarla. Un golpe, una avería o un sensor bloqueado la rompen.
- **Sensores que avisan solos.** Si el sensor mide siempre y calla mientras nada cambia, el silencio informa. L cuenta **lecturas pedidas**, no mensajes: con una señal constante basta un mensaje y L puede crecer sin límite.
- **Cámaras.** Un píxel u objeto puede cambiar del todo entre fotogramas. Sin una cota física de cambio, cada lectura caduca al instante y no se ahorra nada. Hace falta un contrato (tamaño, permanencia), ya tratado en "../video/INFORME.md".
- **Cota demasiado prudente.** L es el mínimo *para ese contrato*. Si la velocidad declarada es el doble de la real, se leerá de más y L no lo dirá.

## 5. Qué existe ya
Todo lo siguiente es CONOCIDO y **visto solo en el buscador** (no se leyó ningún artículo completo):
- Datos en movimiento con velocidad acotada y consultas mínimas: Kahan, 1991, citado en [Mount y otros](https://www.cs.umd.edu/%7Emount/Papers/socg04-motion.pdf).
- Entidades móviles cuya incertidumbre crece desde la última consulta, comparadas con un óptimo que conoce las trayectorias: [congestión](https://arxiv.org/pdf/2205.09243) y [centros](https://arxiv.org/pdf/2304.10028). Es lo más cercano.
- Conjuntos testigo (toda solución debe consultar al menos uno): [incertidumbre explorable](https://link.springer.com/chapter/10.1007%2F978-3-319-94418-0_16).
- Datos que caducan y decisiones con «y/o»: [RTSS 2015](https://cse.buffalo.edu/~lusu/papers/RTSS2015.pdf).
- Vigilar los k mayores con pocos mensajes: [Top-k](https://arxiv.org/pdf/1410.7912).
- La técnica de saldos es la primal-dual habitual en [problemas de alquiler y cobertura](https://arxiv.org/pdf/1805.02994).

No encontré este enunciado para K de n con la cota L calculada en marcha. La búsqueda fue corta (seis consultas), así que **no lo llamo nuevo**: es una combinación natural de piezas conocidas. La fecha límite de un solo sensor ya está en "../sensores_bateria/INFORME.md", con una patente activa que consultar.

## 6. Uso y pendiente
**Encaja** cuando la lectura se pide y cuesta (análisis, inspección, consulta de pago, despertar un equipo) y la pregunta es de grupo: ¿queda alguna bomba disponible?, ¿funcionan K de n réplicas? **No encaja** cuando el sensor ya mide solo o cuando la lectura es casi gratis.

El método no hace lecturas extra para calcular L; su precio es la elección menos libre del sensor (la columna «Con cota»). Hace pocas sumas por sensor en cada decisión. No se midió su energía.

Pendiente:
- factor exacto con K intermedio y todos los sensores de igual velocidad: la construcción simple solo da n/K;
- cerrar el caso con azar entre (n+1)/2 y n;
- un mínimo válido con ruido o con riesgo pequeño;
- datos reales con una cota de cambio defendible.

Reproducir: `prueba.py` (15 s) y `mixto.py` (2 s). Datos en `resultados.json` y `mixto.json`.
