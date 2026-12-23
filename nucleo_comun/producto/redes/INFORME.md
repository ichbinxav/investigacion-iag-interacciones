# Redes y antenas móviles: mínima información para elegir haz (23-12-2026)

## Respuesta
**La decisión.** Una antena de ondas milimétricas no necesita saber la potencia de sus 64 haces. Necesita **un haz que no quede más de 3 dB por debajo del mejor**.

**Lo que basta.** Hay un certificado exacto y muy barato: si se conoce la energía total recibida E, se para cuando el mejor haz medido, multiplicado por 2 (3 dB), iguala o supera toda la energía que falta por explicar. Está demostrado que basta y que, sin más información, con menos no se puede. Si no se conoce E ni ninguna otra cota, **solo certifica medir los 64**.

**Lo medido, con canales inventados y contando E como una medida más:**
- El certificado exacto **no cumple el criterio de éxito** que fijé: gana un 44 %, empata (11 %) y pierde (28 % más caro) según el entorno.
- Una regla con riesgo del 1 % que usa esa misma cuenta **sí lo cumple**: 45 %, 29 % y 23 % menos haces medidos que el mejor rival sencillo.
- Con error de ±0,5 dB en cada lectura, el certificado exacto solo gana en uno de los tres entornos.

**Lo que frena el producto.** E no es hoy una medida estándar del barrido de bajada. Sin un detector o una cota de E, este ahorro no existe. Tampoco es ahorro de energía: son medidas de haz.

**Dónde no llega.** En antenas totalmente digitales (lo normal por debajo de 6 GHz) una señal del móvil ya da el canal en todos los elementos: no hay barrido que recortar. El barrido general de la celda tampoco se puede recortar por usuario, porque sirve para encontrar móviles aún desconocidos.

## Qué decide la red y qué basta
| Decisión | Qué usa hoy | Mínimo que basta | Certificado posible | Ya se hace |
|---|---|---|---|---|
| Elegir haz | Barrido, o modelo que mide 8–32 de 64 | Unos pocos haces y la energía total | Exacto si se conoce E; con riesgo si no | Barrido en dos etapas, IA, parada temprana |
| Dormir una celda de capacidad | Contadores de carga y previsión | Una **cota superior** de la carga total y si cada móvil activo tiene otra cobertura; no el detalle por móvil | Exacto para el instante actual; con riesgo para los próximos minutos | Sí, de serie en los grandes fabricantes |
| Avisar de avería | Contadores periódicos | Si un contador ha cruzado su límite | Exacto si el equipo avisa al cruzar | Sí, avisos por umbral |

La primera fila está probada aquí. Las otras dos son DEDUCIDO: no las he medido. Dormir celdas es donde está el dinero de la energía, pero ahí el competidor es el propio fabricante de la antena.

## El certificado
**Hipótesis.** N ≥ 3 haces ortogonales que cubren todo el espacio de la antena; potencias p₁…p_N ≥ 0 fijas durante el barrido; E = suma de todas, conocida (Parseval); lecturas sin error; tolerancia λ ≥ 1 (3 dB: λ ≈ 2). Se ha medido el conjunto S. Sea m el mayor valor medido (0 si no hay ninguno) y R = E − Σ_S p lo que falta. Una respuesta i es válida si λp_i ≥ max p.

**Teorema (DEMOSTRADO).**
1. *Basta.* Si λm ≥ R, el mejor haz medido es válido.
2. *Con menos no.* Si |S| ≤ N−2 y λm < R, ninguna respuesta es segura.
3. *Certificado mínimo.* Es el menor k ≥ 1 con λp₍₁₎ ≥ Σ_{i>k} p₍ᵢ₎, con las potencias de mayor a menor; y como mucho N−1.
4. *Encontrarlo cuesta más.* Todo método determinista necesita N−1 medidas en algún caso cuyo certificado mínimo es 1.
5. *Sin cota de E,* hacen falta las N.

*Demostración.*
1. Cada haz no medido vale como mucho R, porque los demás no son negativos. Luego λm ≥ R y λm ≥ m cubren a todos.
2. Quedan al menos dos haces sin medir y R > 0. Si se responde un haz i medido, es posible que toda R esté en uno no medido: R > λm ≥ λp_i, y falla. Si se responde uno no medido j, es posible que toda R esté en otro no medido: p_j = 0, y falla. Ambos casos son compatibles con lo medido.
3. Por 1 y 2, con |S| ≤ N−2, S certifica si y solo si λ·max_S p + Σ_S p ≥ E. Entre los conjuntos de tamaño k, los k mayores hacen máximos los dos sumandos a la vez. Con N−1 medidas la que falta se conoce por resta.
4. El adversario contesta 0 a las N−2 primeras. Entonces m = 0 < R = E y, por 2, no se puede parar. El caso con toda la energía en un haz aún no medido es compatible y se certifica midiendo solo ese.
5. Si queda un haz sin medir y sin cota, puede valer más de λ veces cualquier otro, o cero si es el respondido. ∎

**Dos extensiones (DEMOSTRADO).**
- *Cota en vez de valor.* Si solo se sabe que Σp ≤ Ē, la condición con Ē sigue bastando: la prueba 1 no cambia. Ya no se afirma que sea mínima.
- *Error acotado.* Si cada lectura y E tienen un error de como mucho η dB, con e = 10^(η/10) y e² ≤ λ, basta λM/e ≥ Êe − (Σ lecturas)/e, siendo M la mayor lectura. El haz elegido vale al menos M/e; cada medido vale como mucho eM ≤ λM/e; cada no medido vale como mucho lo que hay a la derecha.

**Alcance.** «Con menos no» vale para quien solo conoce E y las lecturas. Si además se cree un modelo del canal (pocos rebotes, un mapa), puede bastar con menos, pero entonces la garantía depende de ese modelo.

**Límite (DEDUCIDO).** Si hay energía difusa D repartida por igual entre los haces, hacen falta al menos unas N(1 − λp₍₁₎/D) medidas. Si D es mucho mayor que el mejor haz, hay que medir casi todo.

**Comprobación (MEDIDO).** Todas las configuraciones enteras con 2 a 4 haces, energía 1 a 6 y λ = 1 o 2: 4.678 situaciones, 0 discrepancias con el enunciado.

**Novedad.** No la afirmo. Una búsqueda breve no encontró esta regla escrita así, pero son dos pasos elementales y hay patentes de parada temprana del barrido.

## Prueba
Criterio escrito antes: `CRITERIO_PREVIO.md`. 64 haces, tolerancia de 3 dB, posición del móvil con 5 m de error por eje, 1.500 casos de ajuste, 1.500 de calibración y 3.000 de examen. Todos los métodos recorren los haces en el mismo orden aprendido.

Haces medidos de media (entre paréntesis, elecciones malas):

| Método | Visión directa | Rebotes | Muy disperso |
|---|---|---|---|
| Barrido completo | 64 | 64 | 64 |
| Jerárquico 8+8 | 16 (7,4 %) | 16 (7,1 %) | 16 (23,9 %) |
| K fijo calibrado | 26 (0,27 %) | 7 (0,10 %) | 8 (1,10 %) |
| **Mejor rival:** parar por umbral según lo previsto | 10,03 (0,57 %) | 4,61 (0,20 %) | 5,17 (0,77 %) |
| Certificado exacto, E incluida | **5,60 (0)** | 4,08 (0) | 6,61 (0) |
| Regla de riesgo con E, E incluida | **5,51 (0)** | **3,26 (0,03 %)** | **4,00 (0,57 %)** |
| Certificado exacto con ±0,5 dB | 5,92 (0) | 7,57 (0) | 15,59 (0) |
| Certificado exacto sin orden aprendido | 33,7 (0) | 25,5 (0) | 34,4 (0) |
| Mínimo a posteriori, E incluida | 2,02 | 3,25 | 4,78 |

**Cuánto puede costar E.** La regla de riesgo deja de ganar si obtener E cuesta más de 5,5, 2,3 y 2,2 medidas de haz, respectivamente.

**El barrido se comparte.** Si varios móviles usan el mismo barrido, hay que emitir la unión de sus haces. Para 1, 4 y 16 móviles: 4,6 / 16,1 / 41,1 en visión directa; 3,1 / 5,8 / 7,1 en rebotes; 5,6 / 10,4 / 13,5 en disperso (sin contar E). El ahorro por móvil no se multiplica por el número de móviles.

### Pruebas añadidas después (`ENMIENDA.md`)
**Cambian los reflectores y no se recalibra** (tres celdas nuevas por entorno):

| | Visión directa | Rebotes | Disperso |
|---|---|---|---|
| Mejor rival: malas | 0,2–1,3 % | 47–90 % | 64–82 % |
| Regla de riesgo con E: malas | 0,07–0,47 % | 0,2–7,8 % | 3,2–11 % |
| Certificado exacto: malas / haces | 0 / 5,7–6,2 | 0 / 34–47 | 0 / 38–43 |

Aquí está el valor del certificado: cuando el modelo caduca, gasta más pero no se equivoca. La regla de riesgo pierde su promesa.

**Energía difusa.** Con un 50 % añadido, el certificado exacto ya cuesta más del doble que el rival en rebotes (10,3 frente a 4,9) y en disperso (16,7 frente a 6,4). En visión directa deja de ganar entre el 100 % y el 200 % (23,5 frente a 20,4). La regla de riesgo siguió por debajo del rival en los 15 casos.

### Defectos de la prueba
- Los canales son inventados. Los reflectores fijos hacen que la posición ayude mucho; en la calle será peor. Los haces son de una línea de antenas, no de un panel.
- No he comparado con una red neuronal como las del estándar. Podría batir al rival de la tabla.
- Los umbrales candidatos salen de los mismos datos de calibración, y K se elige probando de menor a mayor. El 95 % de confianza es, por eso, aproximado. Los fallos de la tabla sí son de datos aparte.
- La primera pasada contaba mal una respuesta por resta; corregido y explicado en la enmienda. No cambió ningún coste.
- No he medido tiempo ni energía. No he pasado los datos por `nucleo.py`: la regla de riesgo es una regla de un solo rasgo escrita aparte.

## Qué se hace ya y cuánto queda
- CONOCIDO, leído mediante resumen automático: un [estudio de gestión de haces con IA](https://arxiv.org/html/2404.15326v1) mide 8, 16 o 32 de 64 haces (87,5 %, 75 % o 50 % menos). Acierta con 1 dB de margen el 75 %, 90 % y 95 %. Da medias, no una garantía por caso.
- CONOCIDO, solo resumen: [SCAN-BEST](https://arxiv.org/abs/2503.13801v5) da garantías de riesgo calibradas para subconjuntos de haces, también con ciertos cambios de datos. **La parte de «riesgo garantizado» ya tiene competencia directa.**
- Visto solo en el buscador: la gestión de haces con IA entra en el trabajo normativo de la versión 19 del estándar; hay patentes de [barrido con salida temprana](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11477664) y de [parada del refinado](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10742295). Hay que revisarlas antes de vender nada.
- **Queda:** frente al barrido completo casi todo el recorte ya lo consiguen los rivales. Lo que aporta la energía total es el 23–45 % de lo que queda y un aviso por caso, si E es barata.

**Peso del barrido (DEDUCIDO).** 64 bloques de 4 símbolos cada 20 ms, con 120 kHz, son 256 de 2.240 símbolos: hasta el 11,4 % del tiempo. Ese es el barrido general, que no se puede quitar por usuario. El ahorro de esta prueba se aplicaría al refinado por móvil, que es otra parte y no he cuantificado.

**Energía.** CONOCIDO: la red de acceso supone de media el 73 % del consumo del operador según [GSMA Intelligence](https://www.gsma.com/services/wp-content/uploads/2022/11/GSMAi-@-managed-services-live-sustainability-Nov22.pdf) (visto solo en el buscador) y más del 80 % del consumo de la red según [este repaso](https://arxiv.org/pdf/2402.11993) (leído en parte). Medir menos haces solo ahorra energía si alarga lo bastante los silencios para apagar componentes. No lo he medido: ahorro de energía **no demostrado**.

## Adaptador, aparato y venta
**Adaptador** (contrato del núcleo): estado = haces medidos, máximo, suma y E; acción = siguiente haz previsto, coste 1; rasgo = máximo / energía que falta; `puede_parar` = la condición del teorema en modo exacto; `fallo` = más de 3 dB peor que el mejor, conocido solo en los barridos completos de auditoría.

**Cabe en el aparato (DEDUCIDO).** Por haz medido: una suma, un máximo y una comparación. El orden aprendido, tal como lo hice, guarda 1.500 × 64 valores (unos 0,4 MB en 32 bits); una tabla por zonas ocuparía menos, sin probar.

**Lo que falta de verdad es E:**
- *Subida, antena analógica o híbrida:* sumar la potencia de cada elemento **antes** de los desfasadores. Exige detectores por elemento. Un solo elemento no sirve, porque con varios rebotes su potencia no representa el total.
- *Bajada:* el móvil no puede medir de una vez la suma de los haces que emite la antena. Haría falta reciprocidad con la subida o una cota guardada.
- *Haces solapados o que no cubren todo:* la igualdad se rompe. Hay que usar una cota, más floja.
- El ruido térmico entra en E y hay que restarlo con margen.

**Quién compra.** El fabricante de antenas o de chips de radio, no el operador: la regla va dentro del planificador de haces. Compraría una función pequeña: *parada temprana con motivo comprobable y aviso cuando el modelo ha caducado*. Para el operador, lo vendible sería una auditoría independiente de decisiones de apagado de celdas, sin probar.

**Veredicto.** Buen caso para enseñar qué es un certificado; mal primer mercado. Exige cambiar el aparato, el estándar ya empuja en la misma dirección y hay patentes cerca.

**Siguiente paso barato:** repetir con potencias reales de los 64 haces de una antena comercial. Si la suma de los 64 varía poco o se puede acotar con el historial, E saldría gratis. Si no, se abandona.

## Repetir
Desde esta carpeta, con `../../turno.sh` delante: `prueba.py` (9 s) → `resultados.json`; `prueba2.py` (38 s, por encima de los 30 s pedidos) → `resultados2.json`.
