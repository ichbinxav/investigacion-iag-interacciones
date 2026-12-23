# Mantenimiento industrial: vibración, temperatura y alarmas

## Respuesta
**Se puede medir mucho menos y demostrarlo, pero eso casi no alarga la batería frente a un sensor bien configurado. La certificación depende de saber lo deprisa que puede empeorar la máquina, y ese dato suele faltar.**

- **Qué hace falta saber de verdad:** si la máquina ha cruzado su límite, con un retraso máximo D, y si el sensor sigue vivo. No hace falta la onda completa. Para saber *qué* pieza falla, sí hace falta más.
- **Cuándo medir:** hay certificado de «basta» y de «con menos no se puede». Medido en simulación con D = 1 h: **30,4 % menos lecturas** que el mejor rival de dos ritmos [28,4; 32,3].
- **Batería:** solo un **1,3 % menos de carga** que ese rival (deducido). **El criterio previo pedía un 10 %: no se cumple.**
- **Frente a medir cada hora sin más,** la carga baja un 36,7 %. Pero el rival sencillo ya consigue un 35,9 %: casi nada de eso es mérito nuestro.
- **Cuántas muestras por medida:** certificar sin ningún riesgo que una máquina está sana obliga a leer casi todo. Con riesgo del 0,1 % bastaron 5.920 de 25.600, pero solo si está muy por debajo del límite. Bajar bien la frecuencia de muestreo gasta 2.560 en la pregunta más habitual. **Ahí también perdemos.**
- **Dónde no se puede:** ante una avería repentina, medir menos retrasa el aviso. Nadie puede prometer un retraso D sin mirar cada D o suponer algo sobre la máquina.

**Qué vender:** no «la mitad de batería», sino un informe por máquina que diga qué averías cubre el plan de medida, con qué retraso y bajo qué hipótesis, y qué lecturas sobran.

## Qué se usa hoy y qué basta
| | Hoy | Mínimo para «¿ha cruzado el límite?» |
|---|---|---|
| Medir | Periodo fijo. Un sensor comercial toma de 1 a 10 s, hasta a 25,6 kHz [1] | Según lo lejos que esté del límite y lo deprisa que pueda empeorar |
| Transmitir | Onda completa, o solo valores resumidos y avisos | Cambios de estado y una señal de vida |
| Guardar | Históricos y espectros | Último nivel y estado. **Para diagnosticar o cumplir una norma no se puede quitar el histórico** |
| Calcular | Valor eficaz, espectro, a veces IA en el sensor | Valor eficaz y una consulta a una tabla |

**Ya se hace (CONOCIDO):**
- El Voyager4 de Analog Devices solo usa la radio si detecta una anomalía. Su fabricante da 0,65 mW enviando datos cada hora y 0,3 mW sin enviarlos [2]. Ese recorte, cerca del 54 %, **ya está en el mercado** y no sería nuestro.
- Hay patentes que cambian la frecuencia de medida según la vida útil restante [3], y otra titulada «Dynamic sampling with wireless battery-powered monitor» [4]. Ambas vistas solo en el buscador; hay que consultarlas con un especialista antes de vender.
- La regla de lectura es la misma idea que la de la carpeta «sensores_bateria», donde ya consta una patente de Omron. **No se afirma novedad.**

**El nivel global no diagnostica.** La velocidad eficaz detecta bien desequilibrio, holgura y desalineación, pero reacciona tarde a los rodamientos [5, visto solo en el buscador]. DEMOSTRADO con un ejemplo: un zumbido constante de valor eficaz 1 y un golpe de altura 10 cada 100 muestras tienen el mismo valor eficaz. Ningún programa que reciba solo ese número puede distinguirlos.

## Certificado 1. Cuándo volver a medir (DEMOSTRADO)
**Hipótesis.** El nivel x es continuo y ln x sube como mucho a velocidad g > 0, conocida. Lectura exacta. Puede ocurrir cualquier señal que cumpla eso. Alarma en T; al cruzarla, sigue cruzada hasta que alguien actúa. Hay que verla como tarde D después del cruce.

**Regla.** Tras medir x < T en el instante t, volver a medir en d(t) = t + ln(T/x)/g + D.

1. **Basta.** El cruce no puede llegar antes de t + ln(T/x)/g. La siguiente lectura llega D después de ese instante o antes de que pase D desde el cruce.
2. **Ningún hueco puede ser mayor.** Con las mismas lecturas previas es posible que el nivel suba a la máxima velocidad. Cruzaría en t + ln(T/x)/g y se vería tarde.
3. **d no decrece.** Mientras x < T, la derivada de ln(T/x)/g es como poco −1, así que la de d es como poco 0.
4. **Inducción.** Si otro plan válido lleva su lectura i en sᵢ ≤ gᵢ (la nuestra), entonces sᵢ₊₁ ≤ d(sᵢ) ≤ d(gᵢ) = gᵢ₊₁. Nunca nos adelanta. Nadie que acierte siempre usa menos lecturas en ninguna señal. ∎

Comprobado por fuerza bruta en cinco configuraciones pequeñas (1.639 señales): 0 desacuerdos.

**Límites.**
- Con error de lectura ±e se usa x/(1−e). «Basta» se conserva; el mínimo exacto se pierde. La prueba medida usa e = 10 %, así que ahí **solo vale «basta»**.
- La señal de vida obliga a un mensaje cada H (DEMOSTRADO en «sensores_bateria»). Con H = 24 h, el ahorro queda acotado.
- Todo depende de g.

### El punto débil: conocer g
Si g es la mayor velocidad vista en m averías comparables e independientes, la siguiente la supera con probabilidad ≤ 1 − 0,05^(1/m), con confianza del 95 % (DEMOSTRADO: si esa probabilidad fuese p, no verla en m averías tendría probabilidad (1−p)^m).

| Averías registradas | Riesgo de que la siguiente sea más rápida |
|---|---|
| 60 | ≤ 4,9 % |
| 299 | ≤ 1 % |
| 2.995 | ≤ 0,1 % |

Una fábrica rara vez tendrá 299 averías comparables (CONJETURA). Un fabricante de máquinas o de sensores podría reunirlas entre clientes. Eso, y no la fórmula, sería el activo difícil de copiar.

## Certificado 2. Cuántas muestras por medida (DEMOSTRADO)
Hay N muestras y cada cuadrado está entre 0 y M. Se pregunta si la media de los cuadrados llega a τ. Sea R = M/τ.

**Sin riesgo.** Para asegurar «está por debajo», si quedan u sin leer y lo leído suma S, hace falta S + u·M < τN; si no, las no leídas podrían valer M y dar alarma. Esa condición también basta. Luego u < N/R: **se ahorra menos de una fracción 1/R**. Con escala ±16 g y límite 1 g, R = 256 y el ahorro es menor del 0,4 %. El mínimo exacto se obtiene dejando sin leer las u muestras mayores. Comprobado en 5.329 casos: 0 desacuerdos.

**Con riesgo, suelo.** Se permite callar una alarma con probabilidad α y dar una falsa con probabilidad β. En la señal nula, el método lee en media n posiciones. Se esconden K = ⌈N/R⌉ golpes de cuadrado M en posiciones al azar; eso es alarma. Encuentra alguno con probabilidad ≤ nK/N; si no, responde igual que en la señal nula. Entonces α ≥ 1 − β − nK/N, es decir, **n ≥ (1−α−β)·N/K**. Aquí son unas 255 muestras. ∎

**Con riesgo, basta.** Se leen n al azar y se declara sana si n·kl(m̂/M, 1/R) ≥ ln(1/α), con m̂ la media vista y m̂ < τ (cota de Chernoff-Hoeffding, CONOCIDA). Si no, se lee todo. Con α = 0,1 % nuestra prueba usa 5.920, unas 23 veces el suelo. **No es mínimo.**

**Límite práctico.** Vale para lo que se mide directamente, como la aceleración. Los límites habituales son de velocidad entre 10 y 1.000 Hz [6, visto solo en el buscador], y eso exige filtrar muestras seguidas: con muestras sueltas al azar no se puede.

## Prueba
El [criterio](CRITERIO_PREVIO.md) se escribió antes. Datos **sintéticos**: 60 averías de ajuste y 300 de examen. No hay datos de máquinas reales.

### Cuándo medir (MEDIDO; la carga y la vida, DEDUCIDAS)
| Retraso D | Lecturas/día: fijo · dos ritmos · propuesta | Lecturas frente a dos ritmos | Carga frente a dos ritmos | Vida (años): fijo · dos ritmos · propuesta |
|---|---|---|---|---|
| 1 h | 24,0 · 1,66 · 1,16 | −30,4 % | −1,3 % | 6,1 · 9,5 · 9,7 |
| 8 h | 3,0 · 1,05 · 1,03 | −2,2 % | −0,1 % | 9,2 · 9,7 · 9,7 |
| 24 h | 1,0 · 1,0 · 1,0 | 0 % | 0 % | 9,7 en los tres |
| 24 h, sin señal de vida | 1,0 · 0,48 · 0,34 | −28,6 % | −0,4 % | 9,7 · 9,8 · 9,9 |

Ninguna alarma tardía en el examen con averías progresivas, aunque una de las 300 empeoró más deprisa que g.

**La batería** sale de las cifras de un fabricante [1]: 10, 8, 5 y 3 años con 1, 12, 24 y 96 envíos diarios. Ajusté 1/vida = a + b·envíos. No es exacto: da 6,1 años donde el fabricante dice 5. Con un envío al día, cerca del 97 % del gasto es fijo. Con la señal de vida diaria, **ni un método perfecto superaría el 1,7 % de ventaja** sobre los dos ritmos con D = 1 h.

**Dónde se pierde (alarmas tardías de 100):**
| | D | Fijo | Dos ritmos | Propuesta |
|---|---|---|---|---|
| Avería repentina | 1 h | **0** | 93 | 97 |
| Avería repentina | 8 h | **0** | 67 | 67 |
| Carga alta 6 h, un día de cada diez | 1 h | **0** | 96 | 96 |
| Carga alta 6 h, un día de cada diez | 8 h | 21 | 96 | 96 |

En esos casos la hipótesis es falsa y el certificado no vale. El remedio es medir cuando la máquina está en carga y añadir un sensor de despertar siempre encendido. Existe uno de 180 nA que mide a 100 Hz [2], pero solo ve golpes fuertes: no certifica rodamientos.

### Cuántas muestras (MEDIDO)
- Máquina a la mitad del límite: 5.920 muestras de 25.600, un **76,9 % menos**.
- Máquina al 70 % del límite: **ningún ahorro**; siempre hubo que leerlo todo.
- Alarmas calladas de 3.000: **0** al azar; **694** con un tramo seguido igual de corto; **1.041** con muestreo regular. De estas, 1.000 son golpes periódicos construidos a propósito para que ese muestreo no los vea, y 41 se deben a que no cubría el final del segundo.
- El criterio pedía además gastar menos que el rival fuerte (2.560 muestras): **no se cumple**. Ese rival no ve golpes por encima de su banda, así que responde a otra pregunta.
- Son muestras, no energía: el sensor sigue encendido el segundo entero.

### Incidencias
Hubo cinco intentos. El primero lo paré por superar los 30 s. Vectoricé el cálculo y afiné el caso de carga variable, que al principio caía siempre en la hora de lectura. El disco se llenó una vez. Mi primera comprobación del calendario daba 243 desacuerdos: aceptaba que una lectura futura justificase un hueco pasado. La corregí en `calendario.py`. No cambié la propuesta, los rivales ni los umbrales de éxito.

## Temperatura y alarmas
- **Temperatura:** sirve el mismo certificado, con una cota física de calentamiento. Está probado en «sensores_bateria»; no lo repito.
- **Alarmas:** una alarma sobra si no hay dos situaciones que pidan acciones distintas y solo se diferencien en ella. Con un histórico se comprueba para lo ya visto, no para lo que nunca ha ocurrido. En seguridad no bastaría para quitarla. **No probado.**

## Adaptador
- **Entrada:** nivel, error de lectura, D, H, límite y tabla de g por tipo de máquina.
- **Salida:** hora de la siguiente medida, estado y motivo.
- **Tamaño MEDIDO:** 38 bytes de código compilado para Cortex-M4 ([adaptador.c](adaptador.c)), más 32 de tabla. **Cabe.** No se ha probado en un aparato.
- **Falta:** saber si la máquina está en marcha y con qué carga, y una auditoría a ritmo fijo que descubra si g deja de valer. Su coste no está descontado arriba y reduciría la ventaja.

## Qué compraría el cliente
| Cliente | Producto | Por qué pagaría |
|---|---|---|
| Fabricante de sensores | Tabla y certificado en su programa interno | Prometer un retraso máximo con sus condiciones. La batería sola no lo justifica |
| Fábrica | Informe de cobertura por máquina | Ver qué averías no cubre hoy su plan |
| Fabricante de máquinas | Base compartida de velocidades de avería | Es lo que da valor al certificado |

**Dinero:** no demostrado. El Departamento de Energía de EE. UU. estima que el mantenimiento predictivo ahorra entre un 8 % y un 12 % sobre el preventivo [7]. Es ahorro de **todo** el mantenimiento predictivo, no nuestro.

**Siguiente paso:** pedir a un fabricante o a una planta históricos con al menos 60 averías fechadas, y contar cuántas fueron repentinas. Si son muchas, este producto no debe reducir medidas en esas máquinas.

## Fuentes
1. [NCD, sensor de vibración v4](https://ncd.io/blog/standalone-smart-vibration-sensor-v4-datasheet). Leída con un extractor automático.
2. [DigiKey, Voyager4](https://www.digikey.com/en/articles/uncovering-vibration-monitoring-voyager4-essentials-for-practicing-engineers). Leída igual; cifras del fabricante.
3. [Patente US 11493379](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11493379) y su familia. Solo en el buscador; no sé con certeza cuál de la familia contiene el texto citado.
4. [Patente US 12553766](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12553766). Solo el título; el documento no se pudo leer.
5. [Nota sobre vibración en rodamientos](https://programminginsider.com/what-vibration-data-can-tell-you-about-a-bearing-before-it-fails/). Solo en el buscador.
6. [Explicación de ISO 20816-3](https://vibromera.eu/?p=13). Solo en el buscador; no he leído la norma.
7. [Fluke, citando la guía FEMP](https://www.fluke.com/en-ph/learn/blog/predictive-maintenance/moving-from-reactive-to-predictive-maintenance). Leída la cita, no la guía.

Archivos: [prueba.py](prueba.py), [resultados.json](resultados.json), [salida.txt](salida.txt), [calendario.py](calendario.py), [calendario.txt](calendario.txt). Los `intento*` conservan las ejecuciones anteriores.
