# Sensores inalámbricos con batería

## Respuesta
**Sí caben los dos certificados, pero no dan un ahorro de batería apreciable en un sensor de temperatura corriente.** El caso estudiado es una nevera con alarma a 8 °C.

- **Qué necesita saber el cliente:** si se ha pasado de 8 °C, con un retraso máximo D, y si el sensor sigue vivo, con un plazo máximo H. No necesita la curva.
- **Lecturas:** basta con volver a medir justo antes de que la física permita una superación sin detectar. Con menos no se puede. Está demostrado para cada señal, si la lectura es exacta y la cota física es cierta.
- **Mensajes:** basta uno por cambio de estado y uno cada H. Con menos tampoco se puede. Un sensor bien configurado ya puede hacerlo: ahí nuestra ventaja es cero.
- **Medido (simulación):** 25,3 % menos lecturas que el mejor rival ajustado con D = 10 s; 11,6 % con 60 s; 2,2 % con 300 s.
- **Energía (deducida):** como mucho un 1,9 % menos de carga que ese rival. **El criterio previo del 10 % no se cumple.**
- **La regla de lectura no es nuestra.** Omron tiene una patente que describe la misma idea, y figura como activa. Hay que consultarla con un especialista antes de vender nada.

El mayor ahorro sale de preguntar al cliente qué H necesita. Pasar de avisar cada 10 minutos a cada hora baja la carga un 54 % (deducido). Eso es configuración, no un algoritmo propio, y el cliente tarda más en saber que un sensor ha muerto.

## Qué se usa hoy y qué basta
| | Hoy | Mínimo para la alarma |
|---|---|---|
| Medir | Dragino comprueba la alarma cada minuto [1] | Depende de lo cerca que esté de 8 °C |
| Enviar | Milesight, cada 10 min por defecto, más un aviso al cruzar el umbral [2]; Dragino, cada 20 min [1] | Cambios de estado y un latido cada H |
| Guardar | Milesight guarda hasta 3.000 registros [2] | Última lectura y estado. Si la ley o el cliente exigen el registro, **no se puede quitar** |

También se conocen el envío solo al cambiar y la predicción en el nodo. Un trabajo con datos reales suprimió hasta el 99 % de los datos, pero la batería solo duró el triple al contar la red [3, visto solo en el buscador]. Quitar datos no quita el mismo gasto.

## Los dos certificados
### Lecturas: DEMOSTRADO
**Hipótesis.**
1. La temperatura f es continua y f' ≤ v(f), con v > 0 conocida, continua y Lipschitz hasta algo por encima de U. Aquí v(f) = (A − f)/τ: A es el ambiente máximo y τ, la rapidez de la sonda.
2. Las lecturas son exactas. Puede ocurrir cualquier señal que cumpla 1.
3. Hay que detectar toda superación que dure al menos D, como tarde D después de empezar. Una más corta puede perderse.
4. En alarma se sigue midiendo cada D.

Sea φ(x) = ∫ₓᵁ ds/v(s) el tiempo mínimo para llegar a U, y φ = 0 si x ≥ U. Aquí φ(x) = τ·ln((A − x)/(A − U)). **Regla:** tras medir en t, volver a medir en d(t) = t + φ(f(t)) + D.

**Basta.** Sea c el inicio de una superación y t la última lectura anterior. Por definición de φ, c ≥ t + φ(f(t)). La siguiente lectura llega en t + φ(f(t)) + D ≤ c + D, así que la ve si aún dura.

**Con menos no se puede.**
1. *Ningún hueco puede pasar de d(t).* Si no se mide entre t y un instante posterior a d(t), es posible otra señal: igual hasta t, sube al máximo permitido, cruza U en t + φ y sigue por encima más de D. Da las mismas lecturas y se detecta tarde.
2. *d no decrece.* Por debajo de U, la derivada de φ(f(t)) es −f'/v(f) ≥ −1. Por encima, φ = 0. Luego, si s ≤ t, d(s) ≤ d(t).
3. *Inducción.* Sean gᵢ las lecturas de la regla y sᵢ las de cualquier otro plan válido, con el mismo inicio. Si sᵢ ≤ gᵢ, entonces sᵢ₊₁ ≤ d(sᵢ) ≤ d(gᵢ) = gᵢ₊₁. La regla nunca va por detrás, así que nadie usa menos lecturas, **ni siquiera conociendo la señal de antemano**. ∎

Con reloj de paso h ≤ D vale igual, porque redondear hacia abajo conserva el orden.

**Límites.** Con error de lectura ±e, usar x + e conserva «basta», pero el paso 2 falla y se pierde el mínimo exacto. Si A o τ son falsos, caen ambos certificados. La minimalidad cuenta lecturas de este sensor, no energía.

### Mensajes: DEMOSTRADO
**Hipótesis.** El sensor puede morir en cualquier momento, morir solo se nota por el silencio, no se pierden mensajes y el receptor debe saberlo en H como máximo.

**Basta** enviar cada cambio y otro mensaje H después del último. **Con menos no se puede:** en un silencio mayor que H, «vivo y sin novedad» y «muerto tras el último mensaje» se ven igual. Además, cada cambio exige su mensaje si debe conocerse al instante. Enviar el latido lo más tarde posible minimiza el total, por la misma inducción. ∎

Con pérdidas de radio, el certificado pasa a tener riesgo y hacen falta confirmaciones o repeticiones, que cuestan batería.

**Novedad: no se afirma.** La regla de lectura tiene un antecedente directo: [Omron, US9792253B2](https://patents.google.com/patent/US9792253B2/en). Calcula el tiempo mínimo hasta el umbral con el cambio máximo histórico y programa ahí la medida. Leí un resumen automático de parte de la página, no las reivindicaciones; caducidad indicada, enero de 2034. Medir de forma óptima para cada señal también tiene antecedentes [4, visto solo en el buscador]. No he encontrado publicada esta minimalidad exacta, pero la búsqueda fue corta.

## Prueba
[Criterio previo](CRITERIO_PREVIO.md), [programa](prueba.py), [resultados](resultados.jsonl). Son señales **sintéticas** que cumplen la física supuesta: cuatro usos de nevera, cinco semanas de examen por uso, A = 30 °C y τ = 10 min. Los rivales miden a dos o tres ritmos según la distancia a 8 °C. Tienen la misma garantía y se ajustaron con otras semillas. Entre dos y tres ritmos elegí el mejor en el propio examen, lo que favorece al rival.

| Lecturas (MEDIDO) | Periodo fijo | Mejor rival por uso | Nuestra regla | Frente al rival |
|---|---:|---:|---:|---:|
| D = 10 s | 1.209.600 | 221.697 | 165.632 | −25,3 % |
| D = 60 s | 201.600 | 102.337 | 90.464 | −11,6 % |
| D = 300 s | 40.320 | 33.351 | 32.632 | −2,2 % |

- La regla igualó el mínimo calculado después en 60 de 60 casos, sin detecciones tardías.
- El éxito previsto (20 % menos lecturas) solo se cumple con D = 10 s.
- Con ruido de ±0,2 °C no hubo detecciones tardías y gastó como mucho un 0,07 % más que el mínimo posterior.
- **Con la física mal supuesta falla mucho.** Con D = 10 s llegaron tarde 425 de 570 superaciones con una sonda tres veces más rápida, y 290 de 541 con ambiente de 45 °C. El periodo fijo no falló ninguna.
- **Si se quiere la curva** a ±0,5 °C cada minuto, sin retraso, enviar al cambiar usó 151.392 mensajes; una regla de punto medio, 143.045 (−5,5 %); el mínimo conociendo el futuro, 87.345. Ese hueco no es todo recuperable: decidir sin conocer el futuro tiene un precio.

La prueba tardó 59,4 s, el doble del límite de 30 s que tenía.

## Energía: DEDUCIDO, no medido
Datos de un ensayo de Dragino [5], con radio rápida (DR5) y pila de 4.000 mAh: reposo 8 µA; envío completo 19,58 mC; vigilancia 0,56 µA; autodescarga máxima del 2 % anual, unos 9,1 µA. El chip SHT4x gasta unos 2,1 µC por lectura [6]. Despertar el procesador cuesta más; **20 y 100 µC son supuestos**.

| Latido de 20 min, D = 10 s | Periodo fijo | Rival | Nuestra regla |
|---|---:|---:|---:|
| 2,1 µC por lectura | 34,22 µA | 34,05 | 34,04 |
| 100 µC por lectura | 44,01 µA | 35,84 | 35,38 (−1,3 %) |

- El máximo frente al rival es 1,9 %, con latido de 60 min. Frente al periodo fijo llega al 26,1 %, pero ese no es el rival fuerte.
- **Techo:** con latido de 20 min, no leer ni enviar **nada** ahorraría solo un 48 %. Para superar ese 50 % hay que cambiar reposo o pila.
- **Otro rival:** un chip como el TMP110 mide una vez por segundo con 3,2 µA [7], y algunas variantes tienen salida de alerta. No necesita suponer A ni τ. Aquí es probablemente la mejor compra.
- **Dónde sí podría pagar:** con estas señales y latido de 20 min, llegar al 10 % frente al rival exige unos 1,2 mC por lectura si D = 10 s, o unos 25 mC si D = 60 s. Apunta a sensores caros de leer, como gas o CO₂ (CONJETURA: no los he probado).

## Adaptador, aparato y compra
- **Adaptador:** umbral, D, H, error máximo de la sonda, A y τ. Produce una tabla de 33 números.
- **¿Cabe? Sí.** La [función en C](adaptador.c) ocupa 52 bytes y [la tabla](tabla.c), 66, compiladas en este Mac; faltan el microcontrolador real y su consumo. En 900 temperaturas nunca prometió más tiempo del seguro ([cálculo](energia.py), [salida](energia.txt)).
- **Núcleo común:** no conviene usarlo aquí. La regla ya es mínima sin aprender, y aprender añadiría riesgo. Sirve la idea común, no `nucleo.py`.
- **Qué compraría el cliente:** una herramienta que convierta «avísame en D, y en H si muere» en una configuración con certificado y con la vida de pila esperada. El comprador natural es el fabricante de sensores caros de leer o quien gestiona miles de nodos. Que paguen por ello es CONJETURA.

## Qué queda abierto
1. Consultar la patente y su alcance por países.
2. Medir la carga real por lectura, reposo y envío en un nodo.
3. Repetir con registros reales y un sensor de gas o CO₂.
4. Obtener A y τ con garantía y añadir una vuelta segura al periodo fijo si algo sube más rápido de lo previsto. Ese aviso puede llegar tarde.
5. Hallar el mínimo con ruido y con pérdidas de radio.

## Fuentes
1. [Dragino LSN50v2](https://docs.dragino.com/docs/LoRaWAN-End-Node/temperature-humidity-sensors/lsn50v2-d20-d22-d23/), leído mediante resumen automático.
2. [Guía Milesight EM320-TH](https://lora-alliance.org/wp-content/uploads/2022/11/EM320-TH-User-Guide-V1.2.pdf), partes leídas.
3. [Raza y otros, predicción en redes reales](https://iris.unitn.it/handle/11572/101713), solo buscador.
4. [Baran, Demaine y Katz](https://erikdemaine.org/papers/Integration_Algorithmica/), solo buscador.
5. [Ensayo de consumo Dragino LSN50](https://cdn.shopify.com/s/files/1/0447/5633/6807/files/Sensor_-_Dragino_-_LSN50_LoRa_Power_Analyzer.pdf), leído. Es del LSN50, no del modelo v2. Tiene un error: 8 µA durante 20 min son 9,6 mC, no 10,32; uso 8 µA.
6. [Hoja SHT4x](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf), tabla leída: 2,2 µA de media a una lectura por segundo, menos 0,08 µA de reposo.
7. [TMP110](https://www.ti.com/product/tmp110), leído mediante resumen automático.
