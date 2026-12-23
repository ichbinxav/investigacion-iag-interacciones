# Iluminación inteligente: qué información basta y cuánto queda por ahorrar (23-12-2026)

## Respuesta
**Hay certificado, pero apenas hay ahorro nuevo que vender. No está demostrado un 50 %.**

- **La decisión es pequeña:** cuánta luz poner en cada zona, es decir, «si hay alguien, lo que falte de luz natural; si no, el mínimo». Basta con saber si la zona cambia de ocupada a libre y si la luz pedida sale de una franja. No hacen falta imágenes, identidades ni la curva completa de luz.
- **El mercado ya hace casi todo esto.** Los sensores normalizados avisan por cambios, con temporizador e histéresis. Hay chips de luz que vigilan solos una ventana y despiertan al procesador cuando se sale de ella.
- **Mi intento de enviar menos mensajes perdió:** entre un 22 % y un 43 % más que la histéresis bien ajustada, y peor en los 30 días de examen.
- **Leer la luz con ritmo variable sí ganó:** entre un 26 % y un 31 % menos lecturas que un periodo fijo bien ajustado, con datos sintéticos. Es ahorro de lecturas, no de energía, y no tiene garantía. Frente a un chip que vigila solo, su valor es casi nulo.
- **La energía está en la lámpara.** Se ahorra apagando y atenuando mejor, no calculando menos. Ensanchar la franja para mandar menos mensajes gastó más luz.

**Qué vendería:** una herramienta que ajusta y certifica los parámetros que ya existen (franja, espera, periodo, latido), no un sensor ni un algoritmo nuevo. Es un producto pequeño. No pondría la iluminación como primer mercado.

## 1. Qué decide, qué usa y qué basta

| Parte | Decisión | Qué suele usar | Mínimo que basta | Qué se hace ya |
|---|---|---|---|---|
| Presencia | ¿Hubo alguien en los últimos T minutos? | Detector de movimiento; a veces radar o cámara | Un aviso al ocuparse y otro al quedar libre | Normalizado: temporizador en el sensor [1][2] |
| Luz natural | Nivel de lámpara dentro de una franja | Luxómetro leído cada poco | Saber cuándo la orden actual deja de valer | Histéresis, tiempo muerto y chips con ventana [2][3] |
| Farola, encendido | ¿Es de noche? | Fotocélula o reloj astronómico | Fecha, hora y lugar, si se acepta ignorar tormentas y sombras | Reloj astronómico (CONOCIDO, sin fuente consultada) |
| Farola, nivel | ¿Qué clase de tráfico hay? | Horario fijo o contador | La clase, no el número exacto de coches | Regulación por tráfico ya instalada [4] |

**Las tres informaciones se encadenan** (DEDUCIDO). Si no hay nadie, la luz natural no cambia la decisión y no hace falta leerla. Es un «y» lógico, no un avance.

## 2. Certificados
Notación: r(t) es la luz artificial necesaria, de 0 a 100 puntos. Una orden u vale si r ≤ u ≤ r+W. Todos son **exactos bajo sus hipótesis**, no estadísticos. Suponen sensor sin error, canal sin pérdidas y ganancia de la lámpara conocida.

### A. Lecturas de luz: suficiencia y minimalidad
**Teorema 1 (DEMOSTRADO).** Hipótesis: r puede saltar a cualquier valor de un rango mayor que W, sin límite de velocidad, y se admite estar fuera de franja como mucho τ segundos seguidos. Entonces leer cada τ basta, y ningún método correcto deja pasar más de τ entre dos lecturas, sea cual sea la señal.

*Basta.* Tras salirse, la siguiente lectura llega en ≤ τ y corrige.
*No se puede menos.* Supongamos un hueco mayor que τ. En él la orden u(t) solo depende de lo leído antes. Se toma otra señal igual en todas las lecturas anteriores y que en el hueco valga, en cada instante, algo para lo que u(t) no sirva; existe porque el rango supera W. El método no la distingue y pasa más de τ fuera. ∎

**Teorema 2 (DEMOSTRADO).** Hipótesis: |r'| ≤ L, no se admite ningún instante fuera, y r no está cerca de 0 ni de 100. El hueco máximo seguro tras una lectura es exactamente W/(2L).

*Prueba.* A los t segundos r puede ser cualquier valor de [r₀−Lt, r₀+Lt]. Una orden vale para los dos extremos solo si 2Lt ≤ W. Si se cumple, u = r₀+W/2 vale para todos. ∎

**Consecuencia.** Leer con ritmo variable solo ahorra si se acepta riesgo o se conoce un límite de velocidad útil. Una nube cambia la luz deprisa, así que L es grande y el certificado casi no ahorra.

### B. Órdenes por radio: el mínimo exacto y el precio de no ver el futuro
**Teorema 3 (DEMOSTRADO).** Conociendo ya el día entero, el mínimo de órdenes lo da mantener la intersección de las franjas [r, r+W] y empezar otra cuando queda vacía.

*Prueba.* Con cada tramo, incluido el instante que lo rompe, no puede una sola orden. Por tanto, cualquier solución cambia al menos una vez tras el inicio de cada tramo y no después del inicio del siguiente. Esos intervalos son disjuntos. ∎

Sirve como **certificado posterior de minimalidad**: cada tramo aporta dos instantes incompatibles.

**Teorema 4 (DEMOSTRADO; el orden logarítmico es CONOCIDO, Yi y Zhang [5]).** Con niveles enteros y sin ver el futuro, elegir la orden central entre las que aún valdrían usa como mucho ⌊log₂(W+1)⌋+1 veces el mínimo. Ningún método determinista mejora ese factor en el peor caso, si r puede saltar y su rango es ≥ 4W+4.

*Cota superior.* Un tramo empieza con W+1 órdenes posibles. Cuando la central deja de valer, r ha subido por encima o ha bajado demasiado, y quedan solo las de un lado: como mucho la mitad. Con s posibles se gastan f(s) = 1+f(⌈(s−1)/2⌉) y f(0) = 0, es decir, ⌊log₂ s⌋+1.
*Cota inferior.* Si el método elige u, el adversario pone r = u+1 (invalida u y las menores) o r = u−1−W (invalida u y las mayores) y conserva el lado mayor, con al menos ⌈(s−1)/2⌉. Fuerza f(W+1) órdenes por tramo, donde bastaba una. Al agotar un tramo empieza otro con las W+1; con la última se elige el lado que acerca r al centro, y por eso basta ese rango. ∎

**La histéresis no tiene esa garantía (DEMOSTRADO).** Con u = r+a y 1 ≤ a ≤ W−1, si r oscila entre 0 y W envía siempre, aunque la orden fija W valdría. **Aun así ganó en la prueba:** mejor garantía en el peor caso no significa menos mensajes en días normales.

### C. Presencia
**Teorema 5 (DEMOSTRADO).** Hipótesis: tiempo continuo, entrega inmediata, lámpara que solo sabe la hora y lo recibido, y un método siempre correcto que envía un número finito de mensajes si nada cambia. Tras cualquier historia, salvo en un número finito de instantes, cada cambio de ocupado a libre o al revés obliga a enviar un mensaje en ese mismo instante. Avisar solo de los cambios basta y lo alcanza.

*Prueba.* Se compara la historia que cambia en t con la que sigue igual. Hasta t son idénticas. Si la segunda no envía en t y la primera tampoco, la lámpara recibe lo mismo y hace lo mismo, pero debería hacer cosas distintas. La segunda solo envía en finitos instantes. ∎

La excepción es real: con cambios a horas fijas, el silencio también informa. Con pérdidas de radio hacen falta latidos y el certificado pasa a ser de riesgo.

**No certificado:** que el detector vea a una persona quieta. Ningún ahorro de mensajes lo arregla.

## 3. Prueba
Criterio escrito antes en `CRITERIO_PREVIO.md`; código en `prueba.py` (15 s). Treinta días sintéticos de ajuste y treinta de examen, de 10 h, con pasos de 10 s. Hay días despejados, mixtos y cubiertos. **No son datos de un edificio.**

### P1. Mensajes: la propuesta falla (MEDIDO)
Mensajes por día, con un latido tras 30 min de silencio:

| Franja W | Histéresis ajustada | Con memoria (teorema 4) | Cociente [95 %] | Mínimo viendo el futuro, sin latidos | Luz media: histéresis / memoria |
|---:|---:|---:|---:|---:|---:|
| 5 | 179,1 | 218,6 | 1,220 [1,200; 1,246] | 118,1 | 43,7 / 43,3 |
| 10 (principal) | 107,7 | 144,9 | 1,345 [1,314; 1,390] | 61,6 | 46,6 / 47,1 |
| 20 | 63,3 | 90,6 | 1,431 [1,397; 1,465] | 30,4 | 52,5 / 51,9 |

- **Techo de lo que queda:** en estos datos, con W = 10, ni un método que viera el futuro bajaría más de un 43 % los mensajes de la histéresis (34 % con W = 5 y 52 % con W = 20).
- **Mandar menos puede gastar más.** De W = 5 a W = 20 la histéresis envía un 65 % menos, pero pone un 20 % más de luz.
- Ejemplo (DEDUCIDO), con una lámpara de 10 W y consumo proporcional a la luz: cada mensaje evitado tendría que ahorrar unos 270 J para compensar.

### P2. Lecturas: gana, sin garantía (MEDIDO)
La primera prueba dio un 36 % menos con W = 10, pero el rival solo podía usar periodos enteros y quedaba en desventaja. **Después del examen** añadí un rival de periodo fraccionario y 30 días nuevos (`contraste.py`). Estas son las cifras que valen:

| W | Lecturas/día, fijo | Lecturas/día, variable | Cociente [95 %] | Tiempo fuera, fijo / variable | Días con más del 2 % fuera |
|---:|---:|---:|---:|---:|---:|
| 5 | 2.400 | 1.778 | 0,741 [0,651; 0,832] | 1,71 % / 1,78 % | 8 / 8 de 30 |
| 10 | 1.600 | 1.141 | 0,713 [0,644; 0,782] | 1,67 % / 1,53 % | 8 / 9 de 30 |
| 20 | 960 | 659 | 0,687 [0,661; 0,714] | 1,63 % / 1,75 % | 8 / 8 de 30 |

- El 2 % se cumple **de media**, no cada día. Treinta días no bastan para un certificado estadístico útil.
- No resta el cálculo de la regla, que es de unas pocas operaciones por lectura.
- El rival de verdad en un aparato moderno es el chip que vigila solo. El OPT3001 declara 1,8 µA típicos y deja dormir al procesador [3]. Ahí se evitan casi todas las lecturas del procesador sin mi regla. No lo he medido.

### P3. Presencia (MEDIDO, sin mérito propio)
Repetir cada 60 s: 259,8 mensajes al día. Avisar de cambios: 13,2, más 14,2 latidos. Es un 89 % menos, pero **ya está normalizado**; solo lo gana quien use un sistema antiguo o mal configurado.

### P4. Comprobación (MEDIDO)
Tres mil señales pequeñas por fuerza bruta (teorema 3 y cota superior del 4) y el juego del teorema 4 hasta 64 niveles: cero desacuerdos. En la oscilación de peor caso, la histéresis envía 400, la memoria 4 y el mínimo es 1.

## 4. Energía: hasta dónde se llega
- **Controlar mejor sí ahorra.** Una revisión de 240 estimaciones da medias del 24 % con presencia, 28 % con luz natural y 38 % combinando métodos [6]. Viene de encender menos y es frente a no tener esos controles. No es ahorro nuestro ni se suma a un sistema ya bien regulado.
- **Farolas:** el buscador muestra cifras de hasta el 50 % frente a LED convencional [4]. No pude abrir el artículo. El rival justo es un horario de atenuación bien puesto, y frente a él no tengo cifra fiable.
- **Encendido en espera:** la norma europea permite hasta 0,5 W en espera conectada [7]. Con una bombilla de 10 W usada 2 h al día, ese máximo serían 11 Wh frente a 20 Wh de luz: el 35 % del total (DEDUCIDO). Calcular menos no lo reduce salvo que la radio y la fuente puedan dormir de verdad. En una farola de 70 W encendida 4.000 h al año sería menos del 1 %.
- **Batería del sensor:** es donde podrían importar los mensajes y lecturas. Hace falta medir reposo, lectura y envío de un aparato concreto. No doy años de vida ni porcentaje.

## 5. Adaptador, aparato y cliente
**Adaptador.** Entradas: ocupación, luz, orden actual, hora. Ajustes: luz objetivo, franja, ganancia de la lámpara, espera, retraso admitido y latido. Salida: orden nueva o silencio, y próxima lectura. Hay que restar la luz propia de la lámpara, o el sensor se perseguirá a sí mismo.

**Con el núcleo común.** Presencia e histéresis no lo necesitan. Solo encaja el ritmo de lectura: caso = una hora, acción = esperar 10, 20 o 60 s, unidades = tiempo cubierto, fallo = pasarse del tiempo permitido. Auditar obliga a leer a ritmo completo parte de las horas, y horas seguidas se parecen entre sí, así que la garantía actual no se aplica tal cual. No lo he ejecutado.

**¿Cabe?** Sí (DEDUCIDO, no probado en placa). La histéresis guarda la última orden; la memoria, dos números más; el ritmo variable, la última lectura, su hora y una velocidad. Son decenas de bytes y sirve aritmética entera. El aprendizaje en Python va fuera del aparato.

**Qué compraría cada uno** (CONJETURA; no he hablado con clientes):
- *Fabricante de sensores:* ajuste automático de franja y latido, y un informe de «mensajes enviados frente al mínimo posible» (teorema 3).
- *Gestor de edificios o alumbrado:* una auditoría de registros que encuentre esperas largas, sensores que repiten y lámparas encendidas sin motivo. El valor está en corregir la configuración.
- *Quien usa cámaras para presencia:* una prueba de que basta un bit por zona. Evita guardar y enviar imágenes, si la detección se hace dentro.

## 6. Dónde no
- No hay 50 % demostrado de energía, dinero ni mensajes frente a un sistema bien ajustado.
- No hay certificado de mínimo para «detectar personas»: depende del sensor y del comportamiento.
- No cambiar niveles de seguridad vial para ahorrar datos; esa decisión es del responsable del alumbrado.

## Abierto
1. Repetir P1 y P2 con registros reales de luz y ocupación, separados por edificio y estación.
2. Medir en una placa el reposo, la lectura y el envío, con el chip de ventana como rival.
3. Conseguir garantía por día con datos dependientes entre sí.
4. Comparar farolas con sensor frente a un horario de atenuación ajustado.
5. Buscar una regla que use memoria solo cuando la señal oscila. No está probada.

## Fuentes
- [1] [Atributos del sensor de ocupación de Zigbee](https://developer.smartthings.com/docs/edge-device-drivers/zigbee/generated/clusters/OccupancySensing.html): visto solo en el buscador.
- [2] [Beckhoff, sensor de luz DALI-2](https://infosys.beckhoff.com/content/1033/tcplclib_tc3_dali/10738058123.html): leído mediante extracción automática. La [parte 303, ocupación](https://infosys.beckhoff.com/content/1033/tcplclib_tc2_dali/4345797387.html), solo en el buscador.
- [3] [OPT3001, Texas Instruments](https://ti.com/document-viewer/opt3001/datasheet): solo en el buscador.
- [4] [Pasolini y otros, Sensors 2024](https://mdpi.com/1424-8220/24/18/5942): solo en el buscador; el acceso falló.
- [5] [Yi y Zhang, Multi-Dimensional Online Tracking](https://home.cse.ust.hk/~yike/soda09.pdf): leídos resumen e introducción. Ya dan el contraejemplo de la regla natural y el factor logarítmico ajustado. La constante exacta de aquí no la presento como nueva.
- [6] [Metaanálisis de Berkeley Lab](https://eta-publications.lbl.gov/publications/meta-analysis-energy-savings-lighting-controls-commercial-buildings): leído el resumen. Avisa de que las simulaciones exageran el ahorro con luz natural al menos un 10 %.
- [7] [Reglamento (UE) 2019/2020, anexo II](https://legislation.gov.uk/eur/2019/2020/annex/II/2020-01-31): leído el límite en esa versión; no comprobé cambios posteriores.
