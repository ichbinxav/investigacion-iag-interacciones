# Climatización de edificios: qué información basta (23-12-2026)

## Respuesta
**Se pueden quitar muchas lecturas con certificado, pero eso apenas ahorra energía ni batería. El dinero está en controlar mejor el edificio.**

- **Qué necesita el sistema.** En una zona con todo/nada, un bit por minuto: calentar o no. En la central, cuántas zonas piden más, y solo hasta un tope de unas cinco.
- **Certificado de suficiencia: sí.** Es exacto si las perturbaciones respetan unas cotas físicas y el sensor es exacto.
- **Certificado de minimalidad: sí, en ese mismo modelo.** Ningún calendario de lecturas, ni conociendo el futuro, usa menos. Con ruido en el sensor deja de ser cierto.
- **Prueba sintética.** Entre un 82 % y un 90 % menos de lecturas que el mejor periodo fijo. Frente al rival fuerte (velocidad aprendida), solo entre un 4 % y un 12 %.
- **Energía del edificio: cero** por leer menos. A igual temperatura, igual calor (demostrado abajo).
- **Batería del sensor:** entre un 1 y un 3 % frente a enviar cada 15 min con radio de bajo gasto (SF7). Con radio de largo alcance (SF12) es mucho frente a enviar cada 15 min (−67 % y −37 %), pero solo un 2-4 % frente a un sensor que ya decide él mismo y envía los cambios.
- **El 50 % de energía no es defendible como promesa general.** Reprogramar bien el control ahorró una mediana del 19 % en 32 edificios reales, y eso ya existe sin nosotros.

**Qué vendería:** no «menos lecturas», sino un **auditor del control** que diga qué puntos deciden de verdad, qué zona fuerza a toda la central y cuándo un dato contradice la física. Falta probarlo con datos reales.

## 1. Qué decide y qué usa

| Nivel | Respuesta necesaria | Hoy | Mínimo |
|---|---|---|---|
| Zona, todo/nada | Encender, apagar o seguir | Muestreo periódico o aviso por cambio | Medir: hasta la fecha límite del teorema. Transmitir: solo los cambios de orden |
| Ventilador central | Bajar presión, o subirla según las peticiones | Cada caja envía peticiones; se ignoran unas pocas | Número de peticiones, truncado en el tope |
| Horario y ocupación | ¿Habrá alguien, y cuándo hay que arrancar? | Horario fijo, a veces presencia | Presencia y hora de llegada; el recuento solo donde cambie el aire exterior exigido |
| Averías | ¿Sensor, válvula y compuerta son coherentes? | Reglas de diagnóstico | Aquí **hace falta redundancia**: quitar puntos puede salir caro |

**Límite en la central (DEMOSTRADO).** Hay N zonas con respuesta sí/no, sin historia ni cotas. Para asegurar «como mucho I piden» hacen falta N−I lecturas negativas: con menos, quedarían más de I zonas sin leer o positivas y todas podrían pedir. Para asegurar «al menos m piden» bastan m positivas y no valen menos. Con 60 zonas e I=2, en el caso tranquilo se leen al menos 58: preguntando solo se ahorra un 3 %. La historia tampoco ayuda si una compuerta puede recorrerse entera entre dos decisiones. Lo que ayuda es que cada caja avise cuando cambia, y eso ya se hace.

## 2. Teorema
**Modelo.** En cada minuto, x' = a·x + b·u + w, con a ≥ 0 y w en un intervalo conocido [w⁻, w⁺]. Cualquier combinación de valores a lo largo del tiempo es posible (sin memoria). Lectura exacta. La orden u sale de una regla fija D(x, u anterior). Hay que acertar la orden de la referencia en todos los minutos y se lee en el minuto 0.

**Lector a la fecha límite.** Lleva el intervalo de temperaturas posibles desde la última lectura. Lee solo cuando ese intervalo contiene temperaturas con órdenes distintas.

1. **Basta (DEMOSTRADO).** La temperatura real está siempre en el intervalo, por inducción. Si no se lee, todas las temperaturas posibles dan la misma orden, que es la correcta.
2. **Con menos no se puede (DEMOSTRADO).** Para cada trayectoria, ningún conjunto de lecturas que asegure todas las órdenes es menor.

*Prueba de 2.*
- Tras una lectura exacta, las anteriores no aportan nada, porque w no tiene memoria. Lo posible en el minuto k depende solo de la última lectura r: es R(r→k).
- Si r ≤ r', entonces R(r→k) ⊇ R(r'→k), porque la temperatura real en r' es una de las alcanzables desde r.
- Sean g₀<g₁<… las lecturas del lector y s₀<s₁<… las de otro calendario válido. Veamos por inducción que sⱼ ≤ gⱼ. Al empezar, s₀ = g₀ = 0.
- Supongamos sⱼ ≤ gⱼ y sⱼ₊₁ > k = gⱼ₊₁ (o que no existe). La última lectura del otro en k es sⱼ, y R(sⱼ→k) ⊇ R(gⱼ→k), que ya contiene dos órdenes distintas. No puede asegurar la orden en k: contradicción.
- El otro calendario hace, pues, al menos tantas lecturas. ∎

**Comprobación (MEDIDO).** 1.500 casos pequeños por fuerza bruta sobre todos los calendarios: coincide en los 1.500.

**Dónde deja de valer**
- **Ruido (DEMOSTRADO con contraejemplo).** Temperatura siempre 0, w entre 0 y 1, umbral 10 y error de hasta 5. Si la lectura del minuto 5 sale 5 por debajo y las posteriores 5 por encima, el lector hace 11 lecturas en 16 minutos y bastaban 2. La suficiencia sí se conserva ensanchando el intervalo.
- **Perturbación con memoria.** El tiempo exterior no salta cada minuto. Un modelo mejor puede necesitar menos: el mínimo es *del modelo declarado*, no de la naturaleza.
- **Tolerancia δ > 0.** Hay suficiencia, no minimalidad.
- **Aceptar riesgo.** Se puede leer menos si se admiten fallos.

**Antecedentes (CONOCIDO).** Fijar la próxima lectura con conjuntos alcanzables es control *self-triggered*. [Gao y otros](https://people.kth.se/~dimos/pdfs/Yulong_Automatica_2019.pdf) (leído en parte) lo hacen con incertidumbre y calculan el mínimo de muestreos sin ella. No afirmo que el teorema sea nuevo: el argumento es corto y puede estar publicado.

## 3. Prueba
Dos edificios sintéticos de un nodo: lento (30 h de constante de tiempo) y rápido (2 h). Ajuste con 30 zonas × 2 días y examen con 60 × 3. Criterio previo en `CRITERIO_PREVIO.md`.

| Lecturas por zona y día | Lento | Rápido | Fallos |
|---|---|---|---|
| **Tolerancia 0,5 °C** | | | |
| Mejor periodo fijo ajustado (10 y 3 min) | 144 | 480 | 0 |
| Velocidad aprendida, sin garantía | 14,8 | 95,5 | 0 |
| Certificado | **14,2** | **84,5** | 0 |
| **Mismas órdenes exactas** | | | |
| Cada minuto | 1.440 | 1.440 | 0 |
| Velocidad aprendida | 53,4 | 259,6 | 0 |
| Certificado probado en el examen | 41,7 | 195,6 | 0 |
| Lector exacto del teorema (posterior) | 39,2 | 176,7 | 0 |

**MEDIDO**
- Criterio principal cumplido: el cociente medio frente al periodo fijo es 0,098 [0,089; 0,108] en el lento y 0,176 [0,171; 0,181] en el rápido. La peor zona queda en 0,167 y 0,226.
- **Corrección propia.** La versión del examen leía también cuando el cruce ya era seguro, así que no era la mínima. La exacta se midió después, sobre los mismos datos, y no cambia ninguna orden.
- **Donde se pierde.** Con una ventana abierta 45 minutos, fuera de las cotas, hay 41 y 48 episodios de fallo. El sistema avisa al leer una temperatura imposible, pero tarde: mediana de 66 min (máximo 240) en el lento y de 15,5 (máximo 67) en el rápido. Un episodio pasó sin aviso.
- **Calor.** Frente al periodo fijo, −0,3 % y −1,7 %. El segundo incumple mi previsión de ±1 %. No es mérito de leer menos: la temperatura media fue 0,049 °C menor y el balance predice justo esa diferencia (0,588 frente a 0,59).

**Límites de la prueba.** Clima suave, sin refrigeración (media interior de unos 23 °C), sensor sin ruido, un solo nodo y cotas correctas por construcción. Muchas horas están lejos del umbral, y eso favorece a los métodos adaptativos. Un aire real puede cambiar en minutos y exigir cotas más anchas.

## 4. De lecturas a energía

**Edificio (DEMOSTRADO para un nodo con pérdidas lineales).** Al integrar C·dT/dt = Q + G − UA·(T−Tₑ), sale: calor = UA·∫(T−Tₑ) + C·ΔT − ∫G. Con las mismas temperaturas, exterior y ganancias, el calor es el mismo se lea lo que se lea. Solo se ahorra calor cambiando temperaturas, pérdidas o ganancias; y energía comprada, además, con mejor rendimiento de máquinas, ventiladores y bombas.

**Qué exige un 50 % (DEDUCIDO).** Con 21 °C dentro, 6 fuera y ganancias equivalentes a 4 °C, quedan 11 °C netos. La mitad del calor exige bajar la media 5,5 °C. Bajar 5 °C el 60 % de las horas, conseguido del todo, da 3 °C: un 27 %. En un edificio ocupado siempre, ni eso.

**Batería del sensor (DEDUCIDO).** Uso la [tabla de un artículo de EnOcean Alliance](https://www.enocean-alliance.org/wp-content/uploads/2023/11/LoRaShortArticleFinal_New.pdf), que cita un estudio de la NTU. Es una fuente interesada. Los 0,5 mJ por despertar sin emitir son un supuesto mío.

| mJ por día (lento / rápido) | Bajo gasto, SF7 | Largo alcance, SF12 |
|---|---|---|
| Enviar cada 15 min | 15.863 / 15.863 | 53.107 / 53.107 |
| Mirar cada minuto y enviar solo cambios | 16.141 / 16.315 | 18.299 / 33.959 |
| Certificado dentro del sensor y enviar solo cambios | 15.442 / 15.693 | 17.600 / 33.337 |

En SF7 el reposo es el 97 % del gasto: ni leyendo cero veces se ahorra más del 3 %. No incluye la señal periódica de «sigo vivo», que hay que añadir a los dos últimos.

## 5. Qué se hace ya y cuánto queda (CONOCIDO)
- **Reglas de la guía 36 de ASHRAE.** [Estudio de campo de LBNL](https://eta-publications.lbl.gov/sites/default/files/2026-11/field-measured_energy_savings_0.pdf) (leído en parte): 38 proyectos, del 2 al 60 % de la energía de climatización, mediana 21 %. Solo reprogramando, 19 %.
- **Control predictivo y por aprendizaje.** [Revisión de 104 trabajos de campo](https://arxiv.org/html/2503.05022v6) (leída con extractor): en los fiables, un 15 % de energía en comercial y un 22 % en vivienda. El 71 % usa protocolos poco fiables.
- **Ocupación.** [PNNL](https://www.pnnl.gov/publications/adopting-occupancy-based-hvac-controls-commercial-building-energy-codes-analysis-cost) (visto solo en el buscador): puede no compensar en oficinas por el precio del sensor.
- **Diagnóstico de averías.** [LBNL](https://eta-publications.lbl.gov/sites/default/files/what_we_learned_from_analyzing_18_0.pdf) (visto solo en el buscador): mediana del 9 % de la energía de todo el edificio.
- **Zona rebelde.** Una sola puede anular el ahorro de la central, según [una adenda de ASHRAE](https://www.ashrae.org/file%20library/technical%20resources/standards%20and%20guidelines/standards%20addenda/g36_2021_t_20240229.pdf) (visto solo en el buscador; no comprobé cuál de las adendas lo dice).
- **Enviar solo si cambia** ya existe en redes de edificios y en [patentes de termostatos](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10042340) (visto solo en el buscador).

Estos porcentajes tienen bases distintas y no se suman. En un edificio ya bien reprogramado puede quedar poco.

## 6. Adaptador, aparato y cliente
**Adaptador.** `ad_clima.py`: estado = intervalo, orden anterior y lectura; única acción, leer. Con el núcleo congelado, 8 zonas-día y 0 órdenes distintas (MEDIDO). El núcleo no lleva el reloj ni propaga el intervalo: eso lo pone la aplicación. Usé una regla fija y no `aprende`, por el defecto conocido de `exacto=True`.

**¿Cabe?** Sí, por cuentas (DEDUCIDO, sin probar en un aparato): dos números, unas pocas constantes y una actualización por minuto, o una tabla de esperas calculada antes. El núcleo en Python no hace falta ahí.

**Quién compra y qué**

| Cliente | Producto | Juicio |
|---|---|---|
| Fabricante de sensores de largo alcance que hoy envía periódicamente | Biblioteca de «próxima lectura» y decisión local | Defendible, pero copiable |
| Fabricante de sensores de bajo consumo o con cable | Lo mismo | No compensa |
| Empresa de control o de servicios energéticos | Auditor: puntos que deciden, zonas rebeldes, datos imposibles | La mejor opción; demanda sin comprobar |
| Dueño del edificio | Ahorro medido en factura | Solo tras un piloto frente a la guía 36 bien ajustada |

## 7. Abierto
1. Repetir con datos reales, ruido y dos nodos (aire y paredes).
2. Obtener cotas que el instalador pueda fijar sin adivinar.
3. Óptimo con ruido o con riesgo pequeño.
4. Probar el auditor: ¿detecta zonas rebeldes antes que las reglas actuales y cuánta energía recupera?

**Reproducir:** `../../turno.sh python -B prueba.py`, y después `despues.py` y `minimo.py`. Los dos últimos son análisis posteriores al examen. Cálculo de la prueba principal: 12 s.
