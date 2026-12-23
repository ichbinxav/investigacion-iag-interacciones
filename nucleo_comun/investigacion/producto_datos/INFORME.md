# Datos públicos para un examen nuevo y limpio (23-12-2026)

## Respuesta

Cuatro sectores, por este orden. No se ha descargado ningún conjunto de datos; la herramienta web guardó tres artículos en PDF fuera de esta carpeta.

| Sector | Datos | Tamaño | Licencia | Rival fuerte | Pronóstico (CONJETURA) |
|---|---|---|---|---|---|
| **1. Revisión humana** | Galaxy Zoo DECaLS, campañas 1 y 2 | Unas 99.000 galaxias, 40 votos o más; 18,7 MB | CC BY 4.0 | Parada óptima calculada con un modelo de los votos; regla de dos umbrales | Gana a la ventaja fija; empata o pierde con el óptimo |
| **2. Documentos para IA** | MuSiQue-Ans | 19.938 preguntas de entrenamiento y 2.417 de desarrollo, 20 párrafos cada una; 271 MB | CC BY 4.0 | Enlace con umbral; selector propio | Empata o pierde |
| **3. Pruebas médicas** | NHANES, tarea de diabetes | 92.062 personas, 45 variables | Condiciones del CDC: solo análisis estadístico | Panel fijo; adquisición voraz (DIME, GDFS); AACO | Dudoso: el panel fijo ya es de los mejores |
| **4. Contadores de energía** | Building Data Genome 2 | 3.053 contadores, 1.636 edificios; repositorio de 432 MB | CC BY-SA 4.0 | El mismo predictor con la regla «mitad», sin núcleo | Empata |

**Recomendación:** empezar por Galaxy Zoo. Es el más pequeño, tiene licencia clara y un número de votos fijado de antemano.

**No espero que el núcleo actual gane con claridad en dos sectores.** Antes de abrir cada examen hay que medir el techo de ahorro en su mitad de desarrollo (`../nucleo_limite/INFORME.md`). Si el techo no llega al 5 % frente al rival fuerte, el examen no se gasta.

**Tres trampas demostradas aquí:**
1. Barajar votos que se dejaron de pedir al haber consenso hace parecer mejores los primeros votos. Por eso Snapshot Serengeti no es la primera opción.
2. Si el suceso buscado es más raro que el riesgo permitido, responder siempre «no» cumple sin mirar nada.
3. Para afirmar «gana en al menos 2 de 4» hay que exigir más en cada sector: nivel 1/60 unilateral.

## 1. Los cuatro sectores

### 1. Revisión humana: Galaxy Zoo DECaLS
- **Pregunta:** ¿qué respuesta es la más votada en «lisa, con rasgos o artefacto»? Acción: pedir un voto. Referencia: todos los votos. Riesgo propuesto: 5 %.
- **Por qué sirve:** la campaña 1 pidió de 40 a 60 votos por galaxia, elegidos al azar; la 2, unos 40. El número no dependía de las respuestas, así que barajar es legítimo (teorema 1a).
- **Hay que excluir la campaña 5:** desde junio de 2019 unas galaxias recibían 40 votos y otras al menos 5.
- **Rivales:** ventaja de m votos; regla de dos umbrales (ya gastó un 30,5 % menos que el núcleo en CIFAR-10H); regla Beta de Adaptive-Consistency; y parada óptima por programación dinámica con un modelo de votos ajustado en desarrollo. Con tres respuestas y hasta 60 votos hay solo C(63,3) = 39.711 estados.
- **Puede ganar** si muchas galaxias son fáciles y unas pocas exigen muchos votos. **Puede perder** porque el óptimo ya usa todo lo que contienen los recuentos. Además, en galaxias casi empatadas un voto cambia la ganadora y obliga a leer casi todo.
- **Cuidado:** solo hay recuentos, no orden ni identidad del votante. Se excluyó a voluntarios anómalos (11 % de los votos). Hay que comprobar que los recuentos son enteros sin ponderar y fijar qué hacer con los empates.

### 2. Documentos: MuSiQue-Ans
- **Pregunta:** ¿están ya todos los párrafos necesarios? Acción: añadir un párrafo. Coste: tokens. Riesgo: 2 %.
- **Por qué es nuevo:** no encontré el nombre en los archivos del proyecto que revisé. Tiene 2, 3 o 4 pasos y distractores elegidos para ser difíciles.
- **Reparto:** aprender con entrenamiento y examinar en las 2.417 de desarrollo. No he comprobado si la parte de prueba publica las respuestas.
- **Puede ganar** porque el número de pasos varía y un tamaño fijo desperdicia. **Puede perder** porque el enlace con umbral ya ganó al núcleo por un 12 %, y aquí el riesgo se concentra en las preguntas de 4 pasos.
- **Cuidado:** muchas preguntas comparten piezas (hasta 100 reutilizaciones de una pregunta simple). Los intervalos deben remuestrear grupos conectados, no preguntas. El selector propio se entrenó con otros bancos: se usa congelado o se reentrena solo con entrenamiento.
- **Descarga:** el tamaño es el de una copia de terceros en Hugging Face. Mejor la de los autores.

### 3. Pruebas médicas: NHANES
- **Pregunta:** ¿coincide la decisión con la de un modelo congelado que ve las 45 variables? Costes publicados por categoría: 2, 4, 5 y 9, según molestia percibida. **No son euros.** Riesgo: 5 %.
- **Por qué sirve:** AFABench ya lo usa con 55.237 / 18.412 / 18.413 casos, así que hay rivales publicados.
- **Cambio natural:** aprender con ciclos antiguos y examinar en posteriores pone a prueba el aviso sin inventar el cambio.
- **Puede ganar** si unas pocas variables gratuitas resuelven muchos casos. **Puede perder** porque en AFABench un método estático (CAE-S) está entre los mejores en Diabetes.
- **Cuidado:** hay variables ausentes y rellenadas, así que la referencia puede apoyarse en datos nunca medidos. Hay que excluir de las variables la prueba que define la etiqueta. Un solo análisis de sangre da varios resultados: cobrarlos por separado inventa ahorro. No demuestra utilidad clínica.
- **Uso:** el acuerdo prohíbe identificar personas y cruzar con datos identificables. No menciona el uso comercial. El paquete ya preparado no muestra licencia; es más limpio partir de los archivos del CDC.

### 4. Energía: Building Data Genome 2
- **Pregunta:** ¿en qué horas se superó un umbral? Acción: «¿hubo alguna superación entre i y j?». Sin error permitido.
- **Por qué sirve:** la única victoria en sensores dependió de una serie con ritmo diario. Aquí hay miles para confirmarla o desmentirla.
- **Rivales:** adaptive, split2, Dorfman y, sobre todo, el mismo predictor con la regla «mitad».
- **Puede ganar** al método adaptive si hay ritmo diario. **No espero que gane a la regla «mitad»**: en el examen anterior costaron exactamente lo mismo, 18.657 preguntas.
- **Cuidado:** los contadores de un edificio se parecen y solo hay 19 emplazamientos. Hay que separar y remuestrear por emplazamiento. El umbral se fija con el primer tramo. La pregunta solo ahorra algo real si el aparato responde máximos por intervalo.
- **Licencia:** «compartir igual»; lo derivado que se distribuya debe llevar una licencia compatible.

## 2. Reservas y descartes

| Datos | Decisión | Motivo |
|---|---|---|
| Salidas de Adaptive-Consistency | **Primera reserva** (IA que responde varias veces) | Repositorio Apache-2.0 y 40 muestras por pregunta. No vi el tamaño ni la licencia concreta de las salidas. Se parece a votos: no contaría como estructura nueva |
| Snapshot Serengeti | Reserva para votos | CC0, 10,5 millones de filas, 520 MB. Se retiraba por consenso (teorema 1b) y la lista de campos del artículo no incluye la hora |
| PTB-XL | Reserva médica | CC BY 4.0, 21.799 electros, 1,7 GB. Quitar derivaciones no equivale a un ahorro claro |
| RTPTorrent | Descartado en este Mac | CC BY 4.0, pero 5,0 GB y quedan unos 2,1 GB libres |
| ChaosNLI | Descartado para producto | 4.645 casos con 100 votos, licencia no comercial |
| RouterBench y SPROUT | Descartados por ahora | No muestran licencia de los datos. Un kNN sencillo iguala o supera a métodos complejos, según sus autores |
| monkey_business | Descartado | MIT, pero solo 127–140 problemas por tarea y 18,5 GB |
| Scania APS | Descartado con riesgo medio | CC BY 4.0; por lo que recuerdo, cerca del 1,7 % de fallos: cae en la trampa 2 |
| CIFAR-10H, HotpotQA, 2Wiki, dígitos | Descartados | Ya usados |

## 3. Demostraciones

### Teorema 1. Cuándo se pueden barajar los votos [DEMOSTRADO]
**(a) Hipótesis:** dado el caso, los votos son intercambiables y su número n se fija sin mirarlos. **Enunciado:** los votos barajados tienen la misma ley conjunta que en su orden real.

*Prueba.* Condicionado al caso y a n, aplicar cualquier permutación fija no cambia la ley, por intercambiabilidad. Una permutación al azar independiente es una mezcla de permutaciones fijas, luego tampoco la cambia. ∎

**(b) Hipótesis:** dado el caso, votos independientes con la misma ley; se deja de pedir cuando una clase llega a m ≥ 2 votos; no actúa ningún otro tope. **Enunciado:** entre los casos con j votos a otras clases,

- P(el primer voto real coincide con la ganadora) = (m−1)/(m+j−1);
- tras barajar, esa probabilidad es m/(m+j).

La segunda supera a la primera en j / [(m+j)(m+j−1)], estrictamente si j ≥ 1.

*Prueba.*
1. La ganadora llega a m justo en el último voto. Por tanto, el último es suyo.
2. Fijados los recuentos, todas las secuencias posibles tienen la misma probabilidad: el producto de las mismas probabilidades de clase.
3. Los m+j−1 votos anteriores contienen m−1 de la ganadora, en cualquier orden. Ninguna otra clase llega a m, porque sus recuentos finales son menores.
4. Luego el primero es de la ganadora con probabilidad (m−1)/(m+j−1). Al barajar los m+j, es m/(m+j).
5. m(m+j−1) − (m−1)(m+j) = j. ∎

*Comprobación a mano:* m = 2, dos clases al 50 %. AA y BB valen 1/4 cada una; ABA, ABB, BAA y BAB, 1/8 cada una. En orden real acierta 3/4; barajando, 1/2 + 1/2·2/3 = 5/6.

**Consecuencia.** Con datos así retirados, un examen barajado sigue siendo válido para «¿coincide con los votos guardados?». No predice el riesgo de pedir votos nuevos, y para el primer voto es optimista.

### Teorema 2. Sucesos raros [DEMOSTRADO]
**Hipótesis:** la referencia responde 0 o 1, con P(1) = π; parar sin consultar está permitido; el riesgo r es la media de desacuerdos. **Enunciado:** si π ≤ r, responder siempre 0 cumple con coste 0.

*Prueba.* Falla exactamente cuando la referencia da 1: su riesgo es π ≤ r y no consulta nada. ∎

**Consecuencia.** El desacuerdo de la mejor respuesta constante debe superar con holgura a r. Si no, hay que prometer el riesgo dentro de los casos positivos, y el núcleo actual solo promete la media.

### Teorema 3. «Gana en al menos dos de cuatro» [DEMOSTRADO]
**Hipótesis:** en cada sector donde no hay ventaja real, la prueba declara victoria con probabilidad ≤ α. No se pide independencia. **Enunciado:** si hay ventaja real en uno o ninguno, la probabilidad de declarar dos o más victorias es ≤ 3α.

*Prueba.* Con una ventaja real hace falta al menos una falsa victoria entre tres sectores: ≤ 3α por la suma. Sin ninguna hacen falta dos falsas; su número medio es ≤ 4α y, por Markov, P(≥2) ≤ 2α. El máximo es 3α. ∎

Con el intervalo habitual del 95 % (α = 0,025) el error puede llegar al 7,5 %. Con α = 1/60 queda en el 5 %. «No pierde más del 3 % en ninguno» no necesita corrección: afirmarlo en falso exige pasar la prueba en algún sector donde es falso.

Son resultados sencillos con técnicas conocidas; no los presento como nuevos.

## 4. Cuántos casos hacen falta [DEDUCIDO, a mano]

**Coste.** n = (z_α + z_β)² s² / Δ², con α = 1/60, potencia del 90 % y s = desviación de la diferencia de costes dividida por el coste medio del rival. Tomo s ≈ 0,25 en votos y 0,35 en documentos, despejados de los intervalos ya publicados. Solo sirven para planificar.

| Ventaja real | Votos | Documentos |
|---|---:|---:|
| 3 % | 810 | 1.580 |
| 5 % | 290 | 570 |
| 10 % | 75 | 145 |

**Riesgo.** Casos para que la cota del 95 % confirme la promesa con probabilidad del 90 %, con la aproximación de Poisson:

| Promesa | Riesgo real: la mitad | Riesgo real: la cuarta parte |
|---|---:|---:|
| 1 % | 2.550 | 915 |
| 2 % | 1.275 | 460 |
| 5 % | 510 | 185 |

- **El riesgo manda sobre el tamaño, no el coste.** Los cuatro bancos alcanzan si los casos fueran independientes.
- MuSiQue va justo: con 2.417 preguntas agrupadas, el tamaño efectivo será menor.
- En energía cuentan los 19 emplazamientos, no los millones de lecturas.

## 5. Protocolo

1. Congelar núcleo, adaptadores, rivales, riesgo y criterio, con huella, **antes** de descargar.
2. Repartir por huella del grupo: galaxia, preguntas conectadas, persona y emplazamiento. El programa que prepara los datos deja el examen en un archivo aparte sin abrir.
3. En desarrollo: calidad de los datos, frecuencia de la respuesta constante y techo de ahorro.
4. **Puerta:** seguir solo si el techo frente al rival fuerte es ≥ 5 %. Publicar también los sectores descartados y no cambiarlos por otros después.
5. Dar a los rivales los mismos casos, rasgos y margen de riesgo.
6. Un solo examen. Contar la auditoría en el coste.
7. **Gana:** intervalo al nivel 1/60 por debajo de 1. **No pierde:** límite superior del 95 % ≤ 1,03. Éxito: dos victorias y ninguna pérdida.

## 6. Qué se comprobó y qué no

- **Leído en su página, artículo o ficha técnica** (la mayoría con una herramienta que resume): tamaños y licencias enlazados abajo. El artículo de Serengeti y la tabla de MuSiQue los leí directamente.
- **Solo visto en el buscador:** los resultados de kNN, la licencia y el tamaño de Scania y las cifras generales de Building Data Genome 2.
- **No ejecutado:** `tamanos.py` esperó los nueve minutos permitidos sin conseguir turno. No hay ninguna medición nueva; las cuentas son a mano.
- **Novedad de los datos:** busqué los nombres principales en archivos `.md`, `.py`, `.json` y `.txt` de las carpetas accesibles. Las únicas coincidencias eran «dices», trozo de «índices» o similar, no estos bancos. No excluye otros nombres o archivos comprimidos.

## 7. Abierto
- El techo real de ahorro en los cuatro bancos.
- Si los recuentos de Galaxy Zoo son enteros sin ponderar.
- Si NHANES admite el uso comercial previsto: conviene preguntar al CDC.
- Qué parte de MuSiQue es de verdad independiente.
- Si algún contador comercial responde máximos por intervalo.

## Fuentes
- Galaxy Zoo: [ficha y archivos](https://zenodo.org/records/4573248), [artículo](https://ar5iv.labs.arxiv.org/html/2102.08414)
- MuSiQue: [repositorio](https://github.com/StonyBrookNLP/musique), [artículo](https://arxiv.org/pdf/2108.00573), [tamaños de la copia](https://huggingface.co/api/datasets/dgslibisey/MuSiQue/tree/main)
- NHANES: [acuerdo de uso](https://www.cdc.gov/nchs/policy/data-user-agreement.html), [tarea y costes](https://ar5iv.labs.arxiv.org/html/1902.07102), [AFABench](https://arxiv.org/html/2508.14734v3)
- Energía: [repositorio](https://github.com/buds-lab/building-data-genome-project-2), [licencia](https://raw.githubusercontent.com/buds-lab/building-data-genome-project-2/master/LICENSE), [artículo, solo buscador](https://arxiv.org/abs/2006.02273)
- Serengeti: [ficha](https://datadryad.org/dataset/doi:10.5061/dryad.5pt92), [licencia](https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.5pt92), [artículo](https://ora.ox.ac.uk/objects/uuid:c3d6de6c-8e94-423e-b8a5-e55ce6971bc0)
- IA: [Adaptive-Consistency](https://github.com/Pranjal2041/AdaptiveConsistency), [su artículo](https://ar5iv.labs.arxiv.org/html/2305.11860), [monkey_business](https://huggingface.co/datasets/ScalingIntelligence/monkey_business), [RouterBench](https://huggingface.co/datasets/withmartian/routerbench), [SPROUT](https://huggingface.co/datasets/CARROT-LLM-Routing/SPROUT), [kNN, solo buscador](https://arxiv.org/pdf/2505.12601)
- Otros: [PTB-XL](https://physionet.org/content/ptb-xl/1.0.3/), [RTPTorrent](https://zenodo.org/records/4046180), [ChaosNLI](https://github.com/easonnie/ChaosNLI), [Scania, solo buscador](https://archive.ics.uci.edu/dataset/421/aps%2Bfailure%2Bat%2Bscania%2Btrucks)
