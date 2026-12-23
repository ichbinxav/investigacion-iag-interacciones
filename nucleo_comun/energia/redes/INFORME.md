# Redes de comunicaciones y antenas móviles: ¿se puede ahorrar el 50 %?

## Respuesta
**No con programas y menos lecturas.** En una red móvil real, los apagados por umbral ahorraron entre el 2,4 % y el 8,1 % de la energía de todas las celdas de la zona probada, estimado con un modelo. Un ensayo de otro operador llega al 34 % frente a no ahorrar nada, y solo 12,9 puntos por encima de los métodos habituales.

**Nuestra idea falló su propio criterio.** En simulación gana alrededor de un 1 % al umbral habitual bien ajustado, cuando se pedía un 10 %. Ni una decisión perfecta le gana más de un 2,5 %. Leer menos tampoco ahorra energía apreciable aquí.

Lo que limita es el consumo fijo del equipo. Las palancas que quedan son equipos que gasten casi nada dormidos, huecos de silencio largos y activar en todas partes lo que ya existe.

## 1. En qué se va la energía
| Dato | Tipo |
|---|---|
| La red de acceso por radio (antenas y estaciones) supone en torno al 73 % de la energía del operador; otras fuentes dan 70-85 % | CONOCIDO [1, leído; 5, visto en el buscador]. Algún resumen atribuye ese 73 % a la electricidad de red y no a las antenas: cifra orientativa |
| La radio supone alrededor del 80 % de la estación (Nokia), o el 78 % de la estación y el 40 % de la red (Analysys Mason, encargo de un fabricante) | CONOCIDO, solo visto en el buscador; no pude abrir el segundo y otra búsqueda no lo confirmó |
| Una radio 5G encendida **sin tráfico** gasta cerca del 72 % de lo que gasta a plena carga. Dormida del todo, el 22 % | DEDUCIDO de los parámetros publicados en [2, leído] |
| En redes fijas, el consumo apenas depende del tráfico y el equipo de casa pesa mucho | CONOCIDO, solo visto en el buscador; no lo cuantifico |

**Parte evitable.** Es la energía de estar encendido sin necesidad. En la zona poco densa de [1], hacia las 15 h había un 36,9 % de celdas encendidas más de las que pedía el tráfico. Son celdas, no energía, y ese mínimo supone que el tráfico se puede mover sin límite.

## 2. Qué se hace ya y cuánto rinde
| Medida | Ahorro | Frente a | Alcance |
|---|---|---|---|
| Apagar amplificadores entre símbolos [2] | 34 % | radio encendida sin carga | una radio, sin tráfico |
| Apagar portadora / dormir del todo [2] | 47 % / 70 % | igual | una radio |
| Cinco políticas de umbral en red comercial, 2023 [1] | hasta 34,5 % | no dormir | solo celdas que pueden dormir |
| Las mismas [1] | **2,4-7,3 %** zona densa; **3,6-8,1 %** poco densa | no dormir | todas las celdas de la zona |
| Ensayo de operador [3] | 21,28 % sin IA; 26,6 % y 34,16 % con IA | sin ahorro | alcance del vatímetro no aclarado en lo que leí |
| Swisscom, dormir radios, celdas y portadoras [4] | cerca del 6 % | no indicado | red de acceso |

Todo CONOCIDO y leído en la fuente. En [1] la energía está **estimada con un modelo** que da consumo cero a la celda dormida: es optimista. Los anuncios de «hasta el 70 %» son de una función en horas de poco tráfico, no de una red.

Frente al método habitual, el mejor caso de [3] es (34,16 − 21,28) / (100 − 21,28) = **16,4 % menos de lo que aún se gastaba** (DEDUCIDO).

## 3. Límites
**Techo por reparto (DEMOSTRADO).** Hipótesis: el consumo total es 1, una parte f es alcanzable, el resto no cambia y el método gasta c ≥ 0.
1. Si se quita una proporción s de la parte alcanzable, queda (1 − f) + f(1 − s) + c.
2. El ahorro es f·s − c, que no pasa de f porque s ≤ 1.
3. Para ahorrar la mitad hace falta s ≥ (0,5 + c)/f; si f < 0,5 es imposible.

Aplicado (DEDUCIDO, con c = 0):
- Tocando solo la red de acceso (f = 0,73), hay que quitarle el **68 %**.
- Tocando solo las radios con f = 0,58 (0,73 × 0,80), hay que quitarles el **86 %**.
- Si las radios son el 40 % de la red, el 50 % es **imposible** aunque gastasen cero.

**Cuándo compensa dormir (DEMOSTRADO; es el conocido punto de equilibrio).** Hipótesis: hueco conocido de duración g; reposo ligero con potencia p; reposo hondo con potencia q < p, energía extra e respecto al ligero y transición total T, durante la que se gasta q.
1. El reposo hondo solo cabe si g ≥ T.
2. En el hueco gasta q·g + e frente a p·g.
3. Gana exactamente si (p − q)·g > e. Por tanto, hace falta g ≥ T y g > e/(p − q).

Caso pequeño, con un **borrador** de 3GPP TR 38.864 [6], valores relativos y celda sin tráfico:

| Tiempo entre señales de presencia | Equipo categoría 1 | Equipo categoría 2 |
|---|---:|---:|
| 20 ms | 36,1 | 5,92 |
| 40 ms | 30,6 | 5,71 |
| 160 ms | 8,38 (−77 %) | 5,55 (**−6 %**) |
| 1.280 ms | 1,92 | 2,96 (−50 %) |

Las columnas usan unidades distintas y no se comparan entre sí. DEDUCIDO; supone 2 ms de emisión y escala lineal con el 16 % de señal, y no incluye tráfico, avisos ni retraso de conexión. **La misma simplificación ahorra un 77 % o un 6 % según lo que tarde el equipo en dormirse.** Es un contraejemplo a prometer un porcentaje común. Más allá de 160 ms hacen falta cambios de norma o ayuda de otra celda.

## 4. Prueba pequeña
Criterio escrito antes: [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md). Son 200 emplazamientos **sintéticos**, 14 días (7 de ajuste y 7 de examen), tres semillas y carga media del 18-19 %. Hay tres radios por emplazamiento y una siempre encendida. **No se midieron vatios**: la energía sale del modelo de [2] y solo cubre las radios.

| Método, en el examen | Energía frente a no dormir radios (1) | Frente al umbral ajustado | Daño (2) |
|---|---:|---:|---:|
| Umbral único bien ajustado (rival) | −25,4 a −26,5 % | — | 0,08-0,09 % |
| Margen único según demanda total | −25,8 a −26,8 % | −0,5 % | 0,06-0,07 % |
| **Propuesta: margen por emplazamiento** | −26,2 a −27,1 % | **−0,9 a −1,1 %** | 0,12-0,13 % |
| Oráculo: decisión perfecta | −27,3 a −28,2 % | **−2,4 a −2,5 %** | 0 |

(1) Con el apagado de símbolos ya activado en todos. (2) Intervalos en que falta capacidad y se podía haber evitado.

**Resultado: FALLA** (MEDIDO en simulación). Se pedía un 10 %. Además, la propuesta causa más daño que el rival, así que su 1 % está favorecido, y no mantuvo en el examen el 0,1 % ajustado. Con un 20 % más de demanda sin reajustar, su daño sube a 0,19-0,21 %, frente a 0,09-0,11 % del rival.

**Menos lecturas** (margen único, MEDIDO en simulación):

| Lecturas | Ahorro conservado | Daño | Resultado |
|---|---:|---:|---|
| cada 5 min | 100 % | 0,06-0,07 % | referencia |
| cada 15 min (3 veces menos) | 96 % | 0,05-0,07 % | útil, pero no era el criterio |
| cada 60 min (12 veces menos) | 85-86 % | 0,06-0,09 % | **falla** (se pedía 90 %) |

Por emplazamiento y cada 60 min se conserva el 91 %, pero el daño sube a 0,26-0,27 % y también falla. Leer menos **aumenta** aquí la energía de las radios. Lo que cuesta leer un contador no lo he medido; el equipo ya lo calcula para repartir la señal.

**Por qué no llega ni el oráculo (DEDUCIDO, en este modelo).** Con una radio encendida sin tráfico y dos dormidas ya se gasta 0,938, frente a 1,31-1,34 del rival: el techo es un 28-30 % sin servir a nadie. Si las radios dormidas gastasen cero, el oráculo no bajaría más del 35-36 %.

**Límites de la prueba.** Demanda inventada; carga movible entre radios sin pérdida; sin interferencias, usuarios lejanos, tiempo de despertar ni coste de cambiar; señalización del 10 % supuesta. Casi todo favorece al ahorro. El cálculo tardó **52 s**, más de los 30 s previstos.

## 5. Cuánto queda
- **Frente a una red que no duerme nada:** ese 25-27 % de las radios serían un 10-16 % de la red si las radios son el 40-58 % (DEDUCIDO, optimista). Lo comprobado en redes reales ronda el 2-8 %.
- **Frente a un umbral ya bien ajustado:** nuestra mejora sería de un 0,4-0,6 % de la red (DEDUCIDO). No justifica un producto.
- **Mejor oportunidad:** redes que solo apagan de noche. En [1], pasar del mejor plan nocturno al más agresivo de día completo subió el ahorro de 3,8 a 7,3 % y de 5,9 a 8,1 %. Es ajuste conocido, no matemática nuestra.
- **El 50 % de la red:** exigiría cambiar equipos, retirar tecnologías antiguas y concentrar las señales, todo a la vez. CONJETURA; aquí no está demostrado.
- **Idea común aprovechable:** ahorrar no es hacer menos operaciones, sino crear pausas más largas que el tiempo de dormirse. Primero hay que mirar el consumo dormido, el tiempo de transición y la distancia al oráculo. Si el oráculo gana poco, no se sigue.

## Abierto
- Vatios reales por emplazamiento, con refrigeración, rectificadores y banda base.
- Repetir con demanda real y límites de cobertura por usuario.
- Qué parte de las redes actuales ya usa apagado las 24 horas.
- Contrastar la tabla de reposo con la versión final de TR 38.864.
- Redes fijas y equipos de casa: solo búsqueda, sin prueba.

## Fuentes
1. [Evaluación en red comercial, INFOCOM 2025](https://dspace.networks.imdea.org/bitstream/handle/20.500.12761/1882/INFOCOM25%20RAN%20energy%20savings%20dspace.pdf?sequence=4), leída por partes.
2. [Modelo de consumo de radios 5G](https://arxiv.org/pdf/2209.11600), leída por partes.
3. [Ensayo de operador](https://arxiv.org/pdf/2507.08403), leída solo la parte de energía.
4. [Ericsson, caso Swisscom](https://www.ericsson.com/en/reports-and-papers/mobility-report/articles/improving-ran-energy-efficiency-with-ai), leída mediante resumen automático.
5. Solo buscador: [5G Americas](https://www.5gamericas.org/wp-content/uploads/2023/12/Energy-Efficiency-and-Sustainability-in-Mobile-Communications-Networks-BP-1.pdf), [Nokia](https://www.nokia.com/asset/f/213911), [Analysys Mason](https://www.analysysmason.com/research/content/articles/ran-energy-efficiencies-rma08) (acceso denegado), [BT](https://bt.com/bt-plc/assets/documents/about-bt/tech-fellowship/towards-a-more-energy-efficient-future-telecoms-network.pdf), [Prysmian](https://www.prysmian.com/staticres/energy-consumption-whitepaper/27/).
6. [Borrador de 3GPP TR 38.864, noviembre de 2022](https://3gpp.org/ftp/tsg_ran/wg1_rl1/TSGR1_111/Inbox/drafts/9.7(FS_Netw_Energy_NR)/%5BPost-111-NWES_TR%5D/draft%20TR%2038.864%20v0.4.0%20for%20NES_post111_V01_FL.docx), leídas las tablas de potencia y transición.

Para repetir: [prueba.py](prueba.py). Datos: [resultados.json](resultados.json), [baliza.json](baliza.json), [salida.txt](salida.txt).
