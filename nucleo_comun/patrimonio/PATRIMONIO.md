# Qué tenemos, para qué sirve y qué falta

23 de diciembre de 2026. Resume las 537 filas de `parte_1.csv` a `parte_6.csv` con las correcciones de [REVISION.md](REVISION.md) ya aplicadas. Si un CSV y este documento no coinciden, vale este: los CSV no se han modificado.

## Lo esencial

1. **Ninguna fila demuestra una ventaja propia frente a la mejor alternativa en una carga real.** Hay teoremas correctos, buenas reglas de decisión y muchos negativos útiles.
2. **Lo más aprovechable ya son reglas:** cuándo parar, cuántos casos hacen falta para prometer un riesgo, cuándo no compensa una política y qué no se puede prometer.
3. **Contexto y WeightLab necesitan una prueba real,** no más teoría. El borrador está en [DOS_PRUEBAS.md](DOS_PRUEBAS.md).
4. **La mayoría de las brechas se cierran con técnica conocida y medidas.** Solo en seis casos he visto un problema matemático que habría que resolver o buscar en la literatura; van marcados como **Problema**.
5. **En WeightLab perdemos hoy frente a EXL3** en el modelo de 0,5B: a igual tamaño, un 11–15 % más de error (estimación).

## Cómo leerlo

| Estado | Qué significa |
|---|---|
| **Demostrado** | Hay prueba escrita y localizada. No implica revisión externa ni que sea nuevo |
| **Reproducido** | Alguien del proyecto repitió la cuenta o el experimento. No lo he repetido yo |
| **Solo afirmado** | La cifra está en un informe y nadie la ha rehecho |
| **Refutado** | Se comprobó que era falso o que dependía de un rival malo |

| Aplicación | Qué significa |
|---|---|
| **Directa** | Las hipótesis se cumplen en esa línea, con las condiciones escritas al lado |
| **Extensión** | Requiere demostrar algo más; se dice qué |
| **Inaplicable** | Alguna hipótesis no se cumple |

«Demostrado» cubre el teorema o la regla, **nunca el porcentaje de ahorro que aparezca al lado**. Una cota de peor caso no se compara con una media medida.

Filas por línea principal: Sensing 153, Memoria y caché 67, Certification 63, Contexto 55, Compute 52, Routing y agentes 41, Interacciones Core 35, Optimizer 27, Decisiones y etiquetado 24, WeightLab 20. Total, 537.

---

## 1. Interacciones Core

### Qué sirve

| Resultado | Filas | Estado | Decisión que permite | Hipótesis | Aplicación |
|---|---|---|---|---|---|
| Se puede parar con certeza si y solo si quedan mundos compatibles y todos dan la misma decisión | 494 | Demostrado, elemental | Regla de parada del modo exacto del núcleo | La lista de mundos contiene la verdad; como mucho f rondas falsas | Directa. En Contexto no, mientras no se puedan enumerar las respuestas posibles |
| Para resolver un paso hay que leer justo los nodos donde discrepan dos reglas compatibles; ese conjunto no crece al aprender | 527 | Demostrado | Leer solo lo dudoso, sin pagar experimentos aparte | Catálogo con la regla verdadera; estado conocido; todas las combinaciones posibles | Directa con catálogo cerrado. En Contexto y Routing falta ese catálogo |
| Cambiar una pregunta obligatoria por otra que la refina nunca aumenta el total de consultas | 404 | Demostrado | Elegir preguntas sin riesgo de empeorar | Mismo coste, sin fallos, regla dentro del catálogo | Extensión: faltan precios distintos y fallos |

### Brechas

- **El núcleo no gana a una regla sencilla.** En votos elige la misma regla que se habría escrito a mano. En documentos gasta un 12 % más que «enlace con umbral» y un 67 % más que el selector histórico (872 frente a 522 tokens; 23 fallos frente a 4). *Técnica conocida:* darle ese selector como acción o como rasgo. Está sin medir en datos nuevos.
- **Aviso de cambios.** El actual falla: en votos los fallos suben al 3,44 % con un 1 % prometido y no avisa. **Ya hay diseño:** un detector con falsas alarmas acotadas ([informe](../investigacion/nucleo_alarma/INFORME.md)). Son piezas conocidas y se ha probado solo con fallos simulados. Falta integrarlo y usar datos nuevos.
- **Verdad fuera del catálogo.** Hace falta repartir el gasto entre leer lo dudoso y hacer controles al azar.

> **Problema 1.** Un catálogo finito H contiene la regla verdadera, salvo con una frecuencia desconocida ρ de casos fuera de él. Cada caso admite leer solo lo dudoso (coste u) o comprobarlo entero (coste c > u). Dados un error máximo α, una frecuencia ρ₁ > α que hay que detectar en D casos con probabilidad 1−β, y una tasa de falsas alarmas, hallar la política de coste esperado mínimo. Hay un suelo demostrado para auditar al azar ([nucleo_auditoria](../investigacion/nucleo_auditoria/INFORME.md)), pero el óptimo con tamaños finitos sigue abierto. Falta además el caso en que los controles se eligen según lo dudoso.

### Negativos que evitan repetir caminos

- Si la regla está fuera del catálogo, la identificación falsa parece un certificado: 109 de 200 casos (410, solo afirmado).
- Diseñar experimentos para aprender la red ahorra un 79,54–79,60 %; leer solo lo dudoso ahorra un 83,22 % sin hacerlos (526–528).
- Con 8 tareas o menos conviene preguntar solo lo necesario; hacia 16, identificar la regla entera (404, 405, 407).

---

## 2. Contexto (IA)

### Qué sirve

| Resultado | Filas | Estado | Decisión que permite | Hipótesis | Aplicación |
|---|---|---|---|---|---|
| **Regla de rango:** conservar todo lo que llega a la r-ésima puntuación mínima de calibración deja el riesgo de omitir algo necesario en r/(n+1) como mucho | 23, 49 | Demostrado, método conocido | Fijar el corte según el riesgo pedido; no recortar si se pide menos de 1/(n+1) | Modelo fijado antes; casos intercambiables; lo necesario está entre los candidatos; **sin tope posterior de tokens** | Directa para evidencia. **No garantiza la respuesta** |
| **Sustituir una respuesta cara por una barata** con riesgo medio acotado | 338 | Demostrado, conformal conocido | Cuándo usar el contexto corto o el modelo barato | Política fijada antes de calibrar; casos intercambiables; respuestas etiquetadas; referencia reproducible | Directa **solo** con esas cuatro condiciones |
| Selector calibrado en el mismo banco: 5.052 de 5.076 preguntas con toda la evidencia y 50,8 % menos tokens | 37 | Reproducido | Recortar a la mitad si hay unos 4.000 ejemplos del cliente | Diez documentos ya cargados; mide evidencia | Directa, sin ventaja propia |
| Curva por frases: ahorrar un 60 % cuesta 39 evidencias más que la política anterior; un 63 %, 86; un 65 %, 107 | 89, 90 | Reproducido, negativo | Elegir el punto de operación | 3.205 preguntas ya usadas | Directa |
| Dos contextos sirven igual para unas preguntas previstas si y solo si no juntan casos con respuestas distintas | 416, 418, 342 | Demostrado, elemental | Rechazar un resumen en cuanto aparece una colisión | Función exacta y **una única respuesta correcta** | Extensión: hay que fijar las preguntas y admitir respuestas parecidas |

**La señal más favorable.** Con Qwen de 0,5B y 400 preguntas, la política C usa un 21,9 % menos de entrada que el filtro de documentos y empata en respuestas: pierde 18 y gana 18 (respuesta contenida como palabras enteras; cuenta rehecha hoy desde los registros). Es exploratorio: banco ya usado y modelo muy pequeño.

### Brechas

- **Ventaja propia.** Frente a BM25 y TF-IDF hay mucha diferencia (3.175 evidencias frente a 1.441), pero **no es ventaja propia**: esos rivales no están entrenados. El clasificador sencillo por documento elige lo mismo en 1.992 de 2.000 casos si recibe nuestro presupuesto (38). *La cierra una medida*, no un teorema: [prueba A](DOS_PRUEBAS.md).
- **Garantía sobre la respuesta.** *Técnica conocida:* calibrar con la pérdida «la referencia acertaba y la versión corta no». Falta un modelo útil; lo medido usa FLAN-T5-small y Qwen de 0,5B.
- **Tope de tokens y documentos que no llegaron.** Poner un tope después rompe la prueba de rango (22). *Técnica conocida:* calibrar la política ya recortada y sumar aparte el riesgo del buscador.
- **Menos ejemplos por cliente.** Con 600 + 600 no se alcanzan las dos metas (30); con unos 4.000, sí. *Técnica conocida:* [no apartar casos para las reglas sencillas](../investigacion/nucleo_menosdatos/INFORME.md) baja el mínimo teórico al 2 % de 452 a 217. Falta medir la curva con el selector entrenado.

> **Problema 2.** Un agente resume su historial en cada paso. Dar una distancia entre historiales y condiciones **comprobables con muestras** para que un error por paso ≤ ε produzca un error final ≤ g(ε, T) que no crezca como T·ε en el peor caso. Para sistemas con contracción existe teoría de bisimulación aproximada. Lo que falta es una condición verificable cuando el paso lo da un modelo de lenguaje; sin ella solo queda medir la cadena entera.

### Negativos

- **El corte mínimo por parejas (337) ya se comparó.** Es óptimo para un objetivo auxiliar, no para la evidencia ni con un tope fijo.
  - HotpotQA: 1.199 aciertos de evidencia con −18,0 % de tokens, frente a 1.202 con −55,6 %. Pierde con claridad.
  - 2Wiki: 1.997 con −46,0 %, frente a 1.991 con −50,4 %. Conserva seis más, pero gasta más. Otro control, «parejas», logra 1.998 con −45,95 %.
- **El selector no se traslada a otro banco:** pierde 194 de 1.205 preguntas (65), o el ahorro cae al 37 % (28). Mover solo el umbral deja el ahorro en el 28 % (47).
- **Tener toda la evidencia no basta:** cinco aciertos perdidos con la evidencia presente (49).
- El orden óptimo de lectura mejora solo un 0,12 % al voraz (336). El híbrido y la política por coste no ganan al control sencillo (41, 45, 48).
- «60 % de ahorro sin perder evidencia» no existe en estos datos. Con la familia de dos umbrales, el máximo sin perder más que la política anterior es el 55,14 % (91).

---

## 3. WeightLab (pesos)

La matriz tiene pocas filas de pesos. Lo principal está en [AUDITORIA_WEIGHTLAB.md](../../AUDITORIA_WEIGHTLAB.md), secciones 61–71, y lo cito desde allí.

### Qué sirve

| Resultado | Fuente | Estado | Decisión que permite | Hipótesis y límites | Aplicación |
|---|---|---|---|---|---|
| **WL28:** salida del 7B en 337 MB. Cambia menos las predicciones que Q5_K calibrado (375 MB) en seis idiomas: razón de KL 0,51 [0,50; 0,53] | Auditoría 66 | Examen congelado y cuentas rehechas por dos revisores | Usar precisión mixta por fila en la capa de salida | Rivales reimplementados; sin velocidad ni tareas; peor fuera de esos idiomas (1,23). **La idea ya está publicada** | Directa en esa capa |
| **Códec con compensación a 4 bits:** −4,9 % de perplejidad frente a nuestro GPTQ reforzado, con calibración adecuada | Auditoría 70 | Examen congelado | Es el códec que hay que desarrollar | Qwen 0,5B; solo capas internas; combina piezas publicadas | Directa en 0,5B; en 7B, sin medir |
| **Abandonar un candidato** cuando su error acumulado alcanza al mejor conserva el ganador exacto | 470 | Demostrado, conocido | Evaluar menos variantes | Suma de términos no negativos; mismos datos | Directa. Ahorro en pesos sin medir |
| **Repartir bits con tope de tamaño** es exacto si los daños se suman, pero no se suman: la mejora real fue el 72–76 % de la prevista | [compresion_bits](../investigacion/compresion_bits/INFORME.md) | Demostrado; medido en tres repartos | Volver a medir el conjunto elegido; no afinar más el optimizador | Qwen 0,5B a 3 bits | Directa |
| **Redondeo conjunto:** el peor error baja casi a la mitad si las entradas no son negativas | 331 | Demostrado; fórmula ya conocida (Reznik, 2011) | Usarlo solo en capas con entradas ≥ 0 | Paso común, sin recorte, entradas en [0,1] | Extensión: falta encontrar una capa real que lo cumpla |

### Brechas

- **Ganar a EXL3 a igual tamaño.** Hoy perdemos: a igual tamaño, 1,112 veces su error a 3 bits y 1,155 a 4 (estimado, 0,5B). Para empatar hay que bajar nuestro error a 0,90 y 0,87 veces el actual. No reiniciar la rejilla cada 128 pesos daría cerca de 0,95 en datos gaussianos: no basta. *Técnica conocida* (más estados, escalas más baratas), sin medir en el modelo.
- **Modelo completo con inferencia real.** Falta un motor que ejecute el códec de 64 estados. Lo que hay es un programa para la capa de salida en Mac y otro de 4 bits probado en Pythia-70M. Es ingeniería: [prueba B](DOS_PRUEBAS.md).
- **Garantía de calidad.** *Resuelta en teoría* con técnica conocida: 169 documentos por idioma admiten un documento malo ([compresion_calidad](../investigacion/compresion_calidad/INFORME.md)). WL28 cumple el límite de daño medio, pero no el de documentos malos: le faltan textos.

> **Problema 3.** Sea ΔL(S) el daño de comprimir los grupos S, con interacciones entre parejas de tamaño η como mucho. Con un tope de bytes, ¿cuántas mediciones **conjuntas** hacen falta, como mínimo, para elegir un reparto a distancia ε del óptimo? Está demostrado que con medidas sueltas el peor caso crece como η·m(m−1) y que ese orden no se rebaja. Falta la relación entre número de mediciones conjuntas y error, en ambos sentidos.

### Negativos

- **WL27:** en inglés empata con Q5_K y pierde en cuatro de los otros cinco idiomas. Ahorra 738 MB al servir, pero no tiempo demostrado.
- **3 bits:** nuestros 3 bits pierden frente a un GPTQ reforzado de 4 (+1,90 %). En 7B, Órbitas 11 dio +16,0 % frente a GPTQ. WL20, a 3,498 bits, da +3,97 % [−0,15; +8,46] frente a su control justo de 4 bits.
- En la capa de salida, bajar un 15,5 % el error de las puntuaciones no mejoró la perplejidad de forma demostrada (1–4). En ese modelo el límite estaba en el cuerpo.
- El redondeo conjunto puede empeorar capas con signos: de 0,01 a 0,99 (335). Con entradas en [−1,1], el redondeo al más próximo ya es óptimo en el peor caso; ese argumento estaba en Base_redondeo.
- **144 predicciones no sirven** para decidir nada (3, 17).
- La cota de localización con sumas (247) es **inaplicable**: exige pocos cambios grandes y el error de cuantización está en todos los pesos.

---

## 4. Memoria y caché

### Qué sirve

| Resultado | Filas | Estado | Decisión que permite | Hipótesis | Aplicación |
|---|---|---|---|---|---|
| **Punto de equilibrio:** recortar sale más caro si la parte del original en caché supera f* = (A−B)/(d·p·T) | 60 | Fórmula demostrada, elemental | Decidir por petición si recortar | Coste lineal. A y B: costes sin caché del original y del recortado; d: descuento; p: precio; T: tokens. El recorte pierde **toda** la caché | Directa. El 56,2 % sale de precios supuestos; sube al 74,5 % si conserva la mitad |
| **Pagar directo un rato y construir después** cuesta menos del doble que acertar el futuro | 375 | Demostrado, conocido | Cuándo crear un índice o compilar | Un elemento, precios constantes, sin caducidad ni límite de espacio | Directa en índices y compilación. **Extensión** en caché comercial de prompts |
| Si dos casos comparten clave y tienen respuestas distintas, ningún método que solo vea la clave acierta ambos | 342, 103 | Demostrado | Ampliar la clave en cuanto aparece una colisión | Una única respuesta correcta | Directa. Evita errores; no ahorra |
| **Certificado mínimo** con recuento, suma y suma de cuadrados | 127 | Demostrado (IX, teorema 2) | Cuánto hay que abrir en un bloque dudoso | Valores ≥ 0, resúmenes exactos | Directa, como mínimo **a posteriori** |
| Contexto delante y recorte igual para todo el grupo: 37–52 % menos de coste de **entrada** aunque ambos usen caché | 71 | Reproducido, simulación | Colocar y recortar de forma estable | 85 grupos y 176 preguntas; sin salida, escritura, caducidad ni selector | Directa |
| Con 16 grupos conocidos bastan, y hacen falta, cinco recuentos para comprobarlos | 465 | Demostrado | Reutilizar solo tras una comprobación barata | Los 16 grupos están presentes; recuentos exactos | Extensión: falta un resumen más barato que leer |

**Qué resumen guardar.** El **máximo por bloque** gana en 11 de 12 configuraciones. Suma y cuadrados solo ganan con bloques de 5 minutos y umbral de 7 kW (2.810 lecturas frente a 3.328). Con 5 minutos y 8 kW, el máximo lee 854 y el orden utilizable, 964. La cifra de 634 es un mínimo a posteriori.

### Brechas

- **Economía real.** No hay facturas, escritura ni caducidad. *La cierra una medida.*
- **Detector de colisiones** en peticiones reales, comparado con versión, permisos y huella digital. *Técnica conocida.*

> **Problema 4.** Llegan peticiones con prefijos que forman un árbol. Escribir un tramo cuesta w por token, releerlo r < 1 y enviarlo sin caché 1. Cada entrada caduca a los τ segundos del último uso y hay un límite de espacio K. Hallar una regla en línea con la menor razón de peor caso frente a quien conoce el futuro. El caso de un prefijo sin caducidad es el alquiler de esquís. Puede que la literatura de caché en línea ya resuelva este: buscarlo antes de intentar demostrarlo.

### Negativos

- Con un 80 % del original en caché que se pierde, recortar siempre cuesta un 71 % más. Con filtro de coste el **ahorro** es del 1,9 % (59, reproducido) o del 5 % (80, solo afirmado).
- Las sumas por grupo son **inaplicables** a memoria digital corriente: sumar o preguntar «¿hay alguno?» obliga a leer el bloque entero. Solo cambia si el resumen ya existe (229, 309).
- La memoria estorba si los grupos cambian (694,79 consultas frente a 639,79) y no ayudó en los traslados reales (467, 469).
- **Refutado:** el ahorro del 60–65 % de agrupar estados iguales usaba un rival lento. Con el rival bueno pierde en 6 de 8 casos (398).

---

## 5. Compute (verificar y reparar)

### Qué sirve

| Resultado | Filas | Estado | Decisión que permite | Hipótesis | Aplicación |
|---|---|---|---|---|---|
| **Presupuesto de fallos compartido:** (f+1)L + f lecturas bastan para L preguntas | 521 | Demostrado; **solo cota superior** | Repetir f+1 veces y reparar lo contradictorio, no 2f+1 fijas | Resultado fijo comparable exactamente; f cuenta los fallos de todo el proceso | Directa **solo con un tope f justificado y sin averías persistentes** |
| **Rondas en grupo:** óptimo adaptativo C(f+1)+f; fijado de antemano, C(2f+1) | 478–480 | Demostrado | Elegir verificación adaptativa o fija | Lo mismo; preguntas de coste uno | Igual. Ver el rival de abajo |
| **Lotes de B canales:** máx(f+1, ⌈k(f+1)/B⌉)+f | 533 con 309 y 478 | Demostrado | Cuántos lotes de comprobación hacen falta | k > 0 dudosos; cualquier grupo de hasta B; **f rondas falsas en todo el proceso**, no por ronda | Igual |
| **Tres vías con una mala y cinco con dos malas** | 149, 164 | Demostrado para todo tamaño (XXX; XXXII §4) | Comprobar lo hallado y usar la vía extra solo si hay desacuerdo | Bloque estable; las demás vías exactas. Con cinco, además, **sumas firmadas exactas** | Directa en Sensing. Extensión en Compute: definir la comprobación sobre salidas numéricas |
| **Proyección al azar** para verificar un producto | 11, 12 | Reproducido; método conocido | Verificar o recalcular según el tamaño | Enteros exactos y verificador fiable | Directa en enteros |
| **Decidir si dos programas de memoria finita son iguales** en toda entrada | 425, 515 | Demostrado, conocido | Cambiar un filtro por otro más rápido sin muestreo | Ambos escritos en el formato estudiado | Directa en ese formato. Extensión en flujos reales: falta el traductor |

**El rival de la 478.** Mantener todos los mundos compatibles gastó menos: la cancelación usa un 29,23 % más de rondas (485, solo afirmado). Con pocos canales, mejor mantener los mundos; con muchos crecen como 2 elevado al número de canales. La cota inferior de la 478 se deduce de un lema de 2011 y el caso de un canal es de 1992. Solo la parte superior con grupos solapados sigue sin antecedente encontrado, y eso no prueba que sea nueva.

### Brechas

- **Redondeo.** Se cierra con técnica conocida. Falta aplicarla y medir. Argumento breve mío, sin revisar:

  > Sea Ĉ = AB + E + F, con E el redondeo normal y F el fallo, fijado antes del sorteo. Se toma r con signos ±1 al azar y se calcula d = Ĉr − A(Br). Sea Tᵢ una cota de |(Er)ᵢ| más el redondeo de la propia comprobación. Se avisa si |dᵢ| > Tᵢ.
  > (a) Sin fallo nunca se avisa. (b) Si algún |Fᵢⱼ| > 2Tᵢ, se avisa con probabilidad ≥ 1/2: fijados los demás signos, los dos valores posibles de (Fr)ᵢ distan 2|Fᵢⱼ|, así que al menos uno tiene módulo ≥ |Fᵢⱼ| > 2Tᵢ. (c) Con m sorteos nuevos, la omisión es ≤ 2⁻ᵐ.

  Con máscaras 0/1 hace falta |Fᵢⱼ| > 4Tᵢ. Los fallos menores **no están cubiertos**, y T puede ser grande en matrices grandes. Esto da el «al menos 1/2» que faltaba para usar en Compute las filas 242, 250 y 322, siempre con ese tamaño mínimo de error.
- **Tope f sin justificar.** Ningún equipo tiene medida su tasa de resultados falsos ni si se repiten. *Es una medida.*
- **Rival.** Falta compararlo con huella, suma de comprobación y doble ejecución con desempate.

> **Problema 5.** Generalizar C(f+1)+f. Cada ronda pregunta por un grupo g a una fuente s, con coste c(g,s). Como mucho t fuentes mienten siempre que quieren y, además, hay hasta f rondas falsas sueltas. Hallar el coste adaptativo óptimo de peor caso, o cotas a un factor constante. Se sabe que la equivalencia de la 478 falla con costes distintos y que una avería persistente rompe su fórmula.

### Negativos

- Verificar gana en 1 de 5 tareas (11). En productos Gram gana con claridad en 2 de 5 matrices; en Diabetes el margen es de un 3 % (12). La suma simple dejó pasar 150 fallos.
- **Si todas las vías fallan igual, no hay garantía posible:** 992 de 992 (149). Con ciertas averías persistentes gana la doble lectura con arbitraje: 60.022 frente a 63.573 (151).
- Nada de esto vale para respuestas de modelos con azar ni para el voto de varios modelos: sus errores se repiten y no tienen tope.

---

## 6. Sensing

Es la línea con más teoría propia y **ningún instrumento real medido**.

### Qué sirve

| Resultado | Filas | Estado | Decisión que permite | Hipótesis | Aplicación |
|---|---|---|---|---|---|
| **Ventanas «k de w»:** leer de derecha a izquierda tiene el menor peor exceso posible | 305 (k = 1 y k = w), 307 y 310 (resto) | Demostrado para todo tamaño; revisado dentro del proyecto | Dejar de buscar una regla determinista mejor en ese criterio | Ventanas consecutivas, bits exactos, coste igual | Directa. No dice nada de la media |
| **Parada con error medio certificado** | 115 | Demostrado (LII, §2–4) | Parar de leer y aprovechar los controles como lecturas | Señal fijada antes del sorteo, direcciones ortonormales, ruido acotado, sin lecturas corruptas | Directa. En Compute y WeightLab, extensión |
| **Localizar hasta 15 cambios entre 256** con 78 sumas, o con 56, 78 o 100 según el caso | 247, 252 (244 y 246) | Demostrado, prueba leída. La 246, con la prueba disponible | Gastar según la dificultad | Señal fijada antes; cambios de 80 a 120; ruido ≤ 1; 4 respuestas malas. **No acota el tiempo de búsqueda** | Directa |
| **Certificado secuencial** con lecturas corruptas | 242 | Demostrado | Mirar tras cada comprobación y parar | Las mismas. Cubre solo omisiones fuera de la lista; el riesgo es **por mapa** | Directa. Confirmar cada candidato se paga aparte |
| **Proponer y luego verificar:** 24 lecturas nuevas dejan en 0,0772 % el riesgo de aceptar algo falso por intento | 250 | Demostrado | Usar buscadores rápidos sin garantía | Candidato congelado antes del sorteo, con valores no nulos ≥ 80 | Directa. Certifica posiciones, no amplitudes |
| **¿Bastan los canales actuales** con hasta t averiados? | 282 | Demostrado (V, teorema 2) | Comprar o no otro canal | s(x,y) + nº de referencias con g_a ≤ 2ε debe ser ≥ 2t+1, para todo par que la referencia fija e infalible no resuelva ya. Incluye x = y, donde las etiquetas no cuentan | Directa. En Routing no se conocen esas cotas |
| **k+2f sumas** para detectar k cambios; 2k+2f para reconstruirlos | 320, 328 | Demostrado | Pagar por localizar solo si hace falta | Sumas lineales fijas y exactas; f cuenta **juntos** los fallos de la referencia y de la lectura nueva | Directa sin ruido; extensión con ruido |
| **Dos palabras fijas** certifican cualquier regla local de cinco bits | 461 | Demostrado | Calibrar con dos patrones | La misma regla en las 16 ventanas y lectura exacta | Directa |

**Medida más favorable:** relaciones entre pares de canales en maíz, 2.434 lecturas frente a 3.666 y 3.806 de los mejores rivales con las mismas anclas (199–202). Se eligió **después** de ver los datos, 13 de 240 espectros quedan fuera de sus cotas y tres muestras concentran casi toda la mejora.

### Brechas

- **Un instrumento real,** con tiempo, energía y precio de una suma frente a una lectura. Las pruebas de grupo dejan de compensar si una suma cuesta unas 7 lecturas. *Es una medida.*
- **Riesgo entre lo aceptado.** Las cotas limitan aceptar algo falso por intento, no la proporción de errores entre lo aceptado. *Técnica conocida* si se estima la tasa de aceptación.

> **Problema 6.** Con 256 posiciones, hasta 15 cambios de módulo entre 80 y 120, ruido ≤ 1 y 4 respuestas arbitrarias, hallar el menor número de sumas binarias no adaptativas que localiza los cambios con riesgo ≤ 0,001. Se sabe que está entre 28 y 78 (247, 249). Aparte, conseguirlo con un algoritmo de tiempo acotado.

### Negativos

- Certificar que una selección se parece al modelo no certifica que acierte: el **percentil 99** del error real fue 12,4 veces el margen. Las lecturas más recientes ganaron en dos de tres horizontes (181–186).
- La ventaja de `adaptive_cost_4` venía de empezar con 4 anclas y no con 8 (196).
- En vino, dígitos y tabla queda menos del 2 % por ganar en el orden de lectura (203).
- La parada secuencial ahorró un 6,6 % en mapas sintéticos y un 0 % en dígitos (243).
- El suelo de información de la 159 vale con posiciones uniformes o como peor caso. **No sirve para descartar a un cliente con estructura:** datos reales gastaron 59.975 consultas, por debajo de su suelo de 154.658.

---

## 7. Decisiones y etiquetado

### Qué sirve

| Resultado | Filas | Estado | Decisión que permite | Hipótesis | Aplicación |
|---|---|---|---|---|---|
| **Parar cuando el ganador ya no puede cambiar** | 262, 8 | Demostrado, una línea | Cancelar votos inútiles | Mayoría con total fijado; ventaja estricta o desempate escrito; votos aún sin pagar | Directa. Conserva el ganador, **no el reparto de votos** |
| **Buscar y auditar al azar:** hallar el 99 % de las excepciones con garantía exige el 43,0 % de las etiquetas | 130, 131 | Solo afirmado; cotas recalculadas | Cuánta certeza comprar | Población cerrada y etiquetas correctas; una semilla | Directa como cuenta |
| **Quitar datos de entrada** con error máximo garantizado frente al modelo: 34 de 48 entradas | 174 | Reproducido | Qué dejar de medir o comprar | Modelo convertido en tabla finita; fidelidad al modelo, no a la realidad | Directa |
| **Campo imprescindible:** más de e parejas de observaciones que difieren **solo** en ese campo y tienen respuesta distinta | 295 | Demostrado (XXII) | Qué campo no se puede quitar | Función determinista, campos binarios, como mucho e errores | **Extensión** con personas: falta un máximo de errores justificado |
| **Confirmar una lista por grupos** al mínimo coste | 309 | Demostrado (XXIX, §1) | Confirmar con «¿hay alguno?» | Máximo cierto de respuestas falsas; un grupo cuesta como una pregunta | Directa en Sensing. **Extensión** en etiquetado |
| Una regla entre campos garantiza ahorro en el peor caso si y solo si no se permite un estado con todos sus vecinos | 493 | Demostrado | Saber antes de medir si la regla ayuda | Bits fijos; hasta f respuestas falsas | Extensión con personas |

### Brechas

- **La regla de certeza no es la mejor en la práctica.** En CIFAR-10H ahorra un 45,9 % imagen a imagen, pero solo un 0,7 % con encargos de 200 en cinco rondas. Parar con **3 votos de ventaja** ahorra un 93,4 % y conserva el 99,62 % de los ganadores (auditoría, sección 59). Es una regla conocida. Falta un lote nuevo y difícil, con dinero y tiempo reales.
- **Errores humanos.** *Técnica conocida:* modelos de acuerdo entre anotadores y una muestra adjudicada por expertos. El tope fijo de errores no se sostiene con personas.

No veo aquí un problema matemático prioritario.

### Negativos

- El 28,3 % de ahorro de las filas 8 y 9 compara con el bosque completo **sin** parada. Con la misma parada, nuestro orden aporta un 4,5 % (36,16 frente a 37,86). No se traslada a votos humanos y en CPU la regla adaptativa fue más lenta.
- Los 157 y 203 encargos evitados no se han reproducido. Lo mejor repetido es 142 en orden por identificador y 158 con órdenes al azar (263).
- Encontrar casi todo es barato (5 % de las etiquetas); **certificarlo** no.

---

## 8. Routing y agentes

### Qué sirve

| Resultado | Filas | Estado | Decisión que permite | Hipótesis | Aplicación |
|---|---|---|---|---|---|
| **Techo con oráculo:** cuánto ahorraría una elección perfecta | 69, 77 | Reproducido, negativo | No construir un selector si el techo no llega | **Todas las opciones ya evaluadas** en cada caso | Directa solo como cuenta: 48,4 % con dos opciones; 60,6 % con cuatro |
| **Alternar un método nuevo con el conocido** cuesta como mucho el doble que el mejor | 379 | Demostrado, conocido | Probar algo nuevo con pérdida limitada | Hay comprobador y los métodos se pueden interrumpir | Directa con comprobador (código con pruebas). Si no, inaplicable |
| **Recuento repartido** cuando mienten hasta f fragmentos | 269 | Demostrado, elemental | Decidir «¿pasa de T?» sin repetir | Fragmentos sin solape, tamaños fiables | Directa |
| **Preguntar primero lo barato y parar** cuesta un 53 % menos que consultarlo todo | 270 | Reproducido, con costes inventados | Usar la regla simple | 16 fragmentos | Directa. La política adaptativa **empata** |
| **Dar más peso a lo reciente** al elegir plan | 162, 165 | Solo afirmado, simulado | Olvidar el pasado cuando hay cambios | Usa el **recuento global ya medido**, no el indicador. Todas las consultas valen lo mismo | Extensión: en agentes solo se ve el coste de la opción elegida |

### Brechas

- **Aprender viendo solo la opción elegida, con cambios.** *Técnica conocida:* bandidos con contexto y olvido. Falta que gane a la mejor regla fija después de pagar la exploración.
- **Techo sin evaluar todas las opciones.** [nucleo_limite](../investigacion/nucleo_limite/INFORME.md) da un suelo certificado con casos resueltos. Falta aplicarlo a tráfico real.

No enuncio un problema nuevo: antes hacen falta costes reales.

### Negativos

- **EXP3:** su garantía equivale a 19.002 lecturas, más que todo el margen (16.484), y gastó más que las reglas simples (136).
- **Cascadas por confianza:** 1 de 20, 11 de 30 y 13 de 50 repartos cumplen la doble meta (53–56, 86–88). Los repartos se solapan.
- Un selector por recompensa perdió un 0,088 % frente a la mejor opción fija; ni la elección perfecta ahorraba más del 0,18 % (389).
- Contra una base local, preguntar directamente es más rápido: 41,9 ms con índice frente a 358,4 ms (240).

---

## 9. Certification (capacidad común)

### Qué sirve

| Resultado | Filas | Estado | Decisión que permite | Aplicación |
|---|---|---|---|---|
| **Casos sin fallos para acreditar un riesgo al 95 %:** 299 para el 1 % y 2.995 para el 0,1 % | 70 | Demostrado, de manual | Presupuestar etiquetas. Con 13 umbrales corregidos, 554 y 5.558 | Directa con fallos sí/no independientes y política fija |
| **Lo que no se lee no se vigila** | 206, 517 | Demostrado | No llamar «certificado» a algo con partes omitidas sin huella o muestra | Directa en todas |
| **Sin estructura no hay certeza barata** | 285, 293, 296, 410 | Demostrado | Elegir entre tasa de riesgo o estructura comprobada | Directa |
| **Riesgo por grupo:** 94,97 % global puede ocultar un 55,56 % en un grupo | 107, 110 | Solo afirmado | Publicar y calibrar por grupo | Extensión: falta usar el grupo predicho, no el real |
| **Rentabilidad:** casos × ahorro > coste de calibrar | 113 | Cuenta comprobada, costes supuestos | No activar una política que no se amortiza | Directa en Contexto, Routing, Etiquetado, Compute y Sensing. Memoria, WeightLab y Core quedan fuera |

**999 y 2.995 no son comparables.** Los 999 casos de la fila 338 acotan el riesgo **medio** en el 0,1 %. Los 2.995 dan una cota con 95 % de confianza. No es un ahorro de muestra.

### Brechas

- **Elegir entre varias políticas.** *Resuelta en teoría* con técnica conocida: fijar las familias antes y recorrerlas de la más segura a la más barata.
- **Encadenar optimizaciones.** Los riesgos medidos por separado no se suman. Hay que medir la cadena final **contra el sistema original** ([union_riesgo](../investigacion/union_riesgo/INFORME.md)).
- **Riesgo por grupo.** *Técnica conocida:* calibración por grupos y corrección por su número. Falta una muestra independiente.

### Negativos

- Con 400 casos no se acredita ni el 1 % (70).
- 2.992 de 3.000 aciertos convivieron con 0 de 50 modelos correctos (440).
- Una garantía de falsas alarmas «para siempre» y un retraso acotado son incompatibles: hay que fijar un horizonte.

---

## 10. Optimizer (capacidad común)

### Qué sirve

| Resultado | Filas | Estado | Decisión que permite | Aplicación |
|---|---|---|---|---|
| **Mínimo con la respuesta conocida** para medir cuánto queda por ganar | 203, 211 | Reproducido (203); solo afirmado (211) | Dejar de perfeccionar donde no hay margen | Directa en Sensing; extensión en Contexto |
| **Probar a la vez los componentes independientes:** 63 y 60 pruebas en lugar de 171 y 204 | 448 | Demostrado | Agrupar pruebas | Extensión en pesos: solo se ve una pérdida global |
| **Buscar el conjunto mínimo por contraejemplos:** 44 comprobaciones frente a 3.344 | 284 | Reproducido | Elegir qué datos pedir | Extensión: falta contar el trabajo interno |

### Brecha

Cobrar siempre el coste de optimizar. En imágenes, un orden aprendido evaluó un 4,82 % menos y tardó casi el doble; al cobrar el aprendizaje quedó en un 1,91 % (471, 472).

---

## 11. Qué hacer primero

1. **Contexto:** guardar un selector que se pueda aplicar a preguntas nuevas. Hoy solo tenemos sus elecciones para las 3.205 antiguas. No necesita GPU.
2. **WeightLab:** ganar a EXL3 en el 0,5B a igual tamaño **antes** de gastar en el 7B.
3. **Compute:** medir la verificación con redondeo frente a huella y repetición, en matrices grandes.
4. **Memoria:** una semana de peticiones reales con su factura.
5. **Teoría:** pasar ventanas (305, 307) y la parte superior de la 478 a un matemático de fuera, y buscar antecedentes de los problemas 3, 4 y 5.

---

## 12. Qué he comprobado de las correcciones

Las he aplicado todas. Este es el respaldo de cada una.

| Comprobación | Filas |
|---|---|
| **Contra el original**, leído dentro del ZIP de Descargas sin extraerlo | 8, 12, 115, 127, 128, 149, 162, 164, 165, 196–207 (elección posterior y 13 de 240), 217, 244, 247, 250, 252, 282, 295, 309, 331 (Reznik), 335, 337, 338, 533 (con XXIX) |
| **Contra registros o informes del proyecto** | 59, 60, 69, 71, 159 y 262 |
| **Solo contra el CSV o la matriz** | 77, 80, 92, 113, 129, 181–186, 218, 235, 242, 320, 328, 342, 375, 478, 485, 519, 521 |
| **Tomada del árbitro, sin comprobar** | 223; antecedentes de 2011 y 1992 de la 478 |

**Matices a la revisión:**
- **337:** la derrota es clara en HotpotQA. En 2Wiki es un intercambio: seis evidencias más a cambio de más tokens.
- **282:** la condición solo se exige a los pares que una referencia fija e infalible no resuelva. El árbitro no lo decía.
- **262:** los 278.424 votos (−45,9 %) están en `votos_cifar10h/registro.log`, no en `post_unoauno.log`.
- **Originales «no localizados»:** he abierto los que cito arriba y están en `OneDrive_1_22-12-2026.zip`. No he recontado las 666 citas.

**Límites.** No he repetido ningún experimento; solo he leído y rehecho cuentas cortas. Leer una prueba sin encontrar fallos no es una revisión externa. «Técnica conocida» se apoya en lo que citan los informes y en conocimiento general: no he buscado en la web. Varios informes de `investigacion/` son de hoy y no consta que alguien los haya revisado.
