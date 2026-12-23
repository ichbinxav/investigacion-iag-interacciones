# Por qué fracasan los productos horizontales de optimización y qué exigiría cada comprador (23-12-2026)

## Respuesta
**Un producto igual para todos que «ahorra» no se sostiene con lo que tenemos. Lo que sí puede ser horizontal es el formato del certificado y un verificador pequeño. El ahorro y la garantía estadística hay que ganarlos aparato por aparato.**

- **La razón de fondo se puede demostrar.** Un certificado estadístico obtenido en un aparato no dice nada de otro si no hay una hipótesis que los una. Para prometer un riesgo del 1 % con 95 % de confianza hacen falta **299 casos sin fallos en cada aparato o versión**: con eso basta y con menos no se puede (sección 2).
- **Los certificados exactos sí viajan**, por ejemplo «la ventaja ya supera todo lo que falta por leer». Solo hay que comprobar sus hipótesis en cada sitio. Ahí está la parte vendible en horizontal.
- **Mi prueba no salió como esperaba: fallaron los tres criterios previos.** El certificado de un aparato valió en casi todos los demás, pero en uno falló el 4,7 % en vez del 1 %. Certificar cada uno ahorró de media un 5-7 % de lecturas frente a un recorte fijo bien ajustado, y a veces salió peor.
- **«Igual que antes» no es «correcto».** En ese mismo aparato, el modelo leyendo todo solo acertaba el 42 %. Un certificado de fidelidad perfecto habría certificado un sistema malo.
- **Los tres compradores exigen cosas distintas.** El fabricante, seguridad y soporte durante años. La empresa de IA, calidad en sus propias pruebas. La gran tecnológica, algo que su equipo no pueda hacer solo.
- **El 50 % en el 60-70 % de los sistemas: no demostrado.** Nada de lo que he visto lo apoya.

## 1. Casos reales
Los he elegido yo: ilustran causas, no miden cada cuánto se fracasa. La lectura de la causa es DEDUCIDA; los hechos son CONOCIDOS.

| Caso | Qué pasó | Qué enseña |
|---|---|---|
| Granulate, optimización automática de servidores | Intel la compró en 2022 por 650 M$, según la prensa, y en octubre de 2024 cerró la línea al revisar su cartera [1] | Buen negocio para sus inversores (habían puesto 45 M$), final para el producto. El comprador puede apagarlo |
| OctoML / OctoAI, optimizar modelos para cualquier chip | Pasó de vender optimización a alojar modelos. Nvidia la compró en 2024 y el servicio cerró a las cinco semanas de avisar [2, fuente secundaria] | La optimización suelta costaba de vender, y el dueño del chip absorbe la capa neutral |
| Neural Magic / DeepSparse, IA rápida en procesadores corrientes | Tras comprarla Red Hat, versiones comunitarias abandonadas en junio de 2025 y foco en vLLM [3] | La ventaja propia acaba dentro de una plataforma abierta |
| Edge Impulse, IA para aparatos pequeños | Más de 170.000 desarrolladores y varios fabricantes de chips; comprada por Qualcomm en 2025 [4] | Tuvo uso horizontal real. Su salida fue un fabricante de chips |
| Termostatos inteligentes | Dos experimentos aleatorios, 1.385 hogares, 18 meses: poca evidencia de efecto en el consumo. El comportamiento de la gente se come el ahorro calculado [5] | Ahorro de ingeniería no es ahorro en la factura |
| Correctores de factor de potencia domésticos | Bajan la corriente, no la factura habitual [6] | El error más parecido al nuestro: mejorar una magnitud que el cliente no paga |
| Iluminación conectada | Más lenta de lo esperado: complejidad, piezas de marcas incompatibles, valor poco claro para el dueño [7] | Instalar puede pesar más que ahorrar |

**Lo que sí funcionó en horizontal.** Dolby obtiene el 93 % de sus ingresos de licencias [8, visto en el buscador]: vende formatos, marca y patentes, no «menos bits». Zstandard entró en el núcleo de Linux en 2017 [9, visto en el buscador]: abierto y con formato publicado. En los dos, lo horizontal es **un formato que otros pueden comprobar**.

### Las siete causas
1. **Se ahorra algo que no se paga.** Menos lecturas no son menos factura.
2. **La parte tocada es pequeña.** Google aceleró un 23 % una pieza y el entrenamiento bajó un 1 % [10].
3. **Cada cliente obliga a certificar de nuevo** (sección 2).
4. **El ahorro no se ve en el contador.** La guía de energía de EE. UU. pide prever más de un 10-15 % del consumo medido para usar el contador general, y avisa de que lo menor se pierde en el ruido [11].
5. **Quien paga no es quien ahorra.** El fabricante paga la pieza; la factura la ahorra su cliente.
6. **El rival es gratis o interno.** El 0,7 % de los ordenadores de Google lo recuperó su propio equipo [10]. En Meta, cambiar un carácter ahorró unos 15.000 servidores al año, según su estimación [12].
7. **El ahorro se gasta en más uso.** Con ahorro unitario s y uso extra g, el consumo queda en (1−s)(1+g). Se anula con g = s/(1−s): un ahorro del 50 % desaparece si el uso se duplica. DEMOSTRADO (álgebra); cuánto crece el uso en cada caso no lo sé.

**Cuánto cuesta verlo en la factura (DEDUCIDO).** Meses *antes* y otros tantos *después*, con ruido normal, independiente y conocido, 5 % de falsa alarma y 80 % de posibilidades de detectarlo:

| Ahorro real | Consumo que varía un 5 % al mes | Un 10 % |
|---:|---:|---:|
| 2 % | 78 | 310 |
| 5 % | 13 | 50 |
| 10 % | 4 | 13 |
| 20 % | 1 | 4 |

Con contadores por equipo o corrigiendo por clima y uso hacen falta menos. Es un orden de magnitud, no un plan.

## 2. Por qué el certificado no se traslada

### T1. Mínimo de casos por aparato — DEMOSTRADO (conocido en lo esencial: «regla del tres»)
**Hipótesis.** K aparatos. En el k, cada caso falla con probabilidad p_k, de forma independiente. No se sabe nada que relacione unos p_k con otros. Una regla mira como máximo n_k casos del aparato k y lo aprueba o no. Se le pide:
- (a) *Seguridad:* si p_k ≥ ε, lo aprueba con probabilidad ≤ δ, sean cuales sean los demás.
- (b) *Utilidad:* si no ve ningún fallo en ningún aparato, aprueba todos.

**Enunciado.** Hace falta n_k ≥ ln δ / ln(1−ε) **en cada aparato**, y con el entero siguiente basta.

**Con menos no se puede.**
1. Tomemos p_k = ε y p_j = 0 en los demás.
2. Con probabilidad al menos (1−ε)^{n_k} no aparece ningún fallo.
3. Entonces la regla ve lo mismo que con un sistema perfecto y, por (b), aprueba.
4. Por (a), (1−ε)^{n_k} ≤ δ. Se despeja n_k. ∎

**Con eso basta.** Aprobar solo si no hay fallos en n_k casos: si p_k ≥ ε, la probabilidad es (1−p_k)^{n_k} ≤ (1−ε)^{n_k} ≤ δ. ∎

**Casos pequeños.** ε = ½, δ = ¼: dos casos. Con n_k = 0 la condición sería 1 ≤ δ: un aparato sin probar no se puede aprobar.

| Riesgo prometido | 1 aparato | 10 aparatos, confianza conjunta | 100 aparatos |
|---|---:|---:|---:|
| 1 % | 299 | 528 cada uno (5.280) | 757 cada uno (75.700) |
| 0,1 % | 2.995 | 5.296 cada uno (52.960) | 7.598 cada uno (759.800) |

La primera columna es mínima. Las otras dos reparten δ entre los aparatos: **bastan**, pero no demuestro que sean mínimas. Si se toleran fallos en la prueba, hacen falta más casos.

### T2. La media esconde al cliente malo — DEMOSTRADO
299 casos sin fallos, sacados al azar del conjunto con pesos w_k, certifican Σ w_k p_k ≤ 1 %. Como todos los sumandos son ≥ 0, del aparato k solo se deduce p_k ≤ 1 %/w_k. Si pesa un 1 % o menos, **podría fallar siempre** sin contradecir el certificado. Por eso una media de toda la flota no sirve a quien compra un modelo concreto.

### Cómo se sale de ahí
| Vía | ¿Viaja? | Precio |
|---|---|---|
| Certificado exacto (cotas, cuentas, sumas de comprobación) | Sí, mientras se cumplan sus hipótesis | Suele ahorrar menos; comprobar hipótesis en cada sitio |
| Certificado estadístico | No | T1 en cada aparato y tras cada cambio que afecte al fallo |
| Cota física que una aparatos | Sí, dentro de la cota | Alguien debe firmarla |

## 3. Prueba pequeña
Dígitos de scikit-learn, seis «aparatos» **simulados**, parada temprana al leer píxeles. Criterios escritos antes en [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md). «Fallo» es decidir distinto que leyendo todo. MEDIDO, 597 imágenes de examen, partición 0:

| Aparato | Acierto leyendo todo | Fallos con el certificado del aparato normal | Fallos con el propio | Píxeles, propio | Píxeles, recorte fijo | Ahorro |
|---|---:|---:|---:|---:|---:|---:|
| Normal | 96,0 % | 0,34 % | 0,34 % | 35,3 | 48 | 26,5 % |
| Luz al 60 % | 91,6 % | 0,34 % | 0,34 % | 49,4 | 48 | **−2,9 %** |
| Ruido | 94,5 % | 0,34 % | 0,34 % | 38,7 | 48 | 19,4 % |
| Imagen corrida un píxel | **41,7 %** | **4,69 %** | 0 % | 62,4 | 56 | **−11,4 %** |
| Saturada | 93,1 % | 1,84 % | 0,17 % | 48,1 | 48 | −0,2 % |
| Columna muerta | 80,9 % | 0 % | 0,67 % | 43,8 | 48 | 8,8 % |

| Criterio previo | Pedía | Salió |
|---|---|---|
| H1: no se traslada | Incumplimiento claro en ≥ 2 de 5 | **No cumplido**: 1 de 5 (saturada, p = 0,04, no llega al listón de 0,01) |
| H2: recertificar compensa | ≥ 20 % menos en ≥ 3 de 6 | **No cumplido**: 1 de 6 |
| H3: la mezcla esconde a uno malo | Media bien y alguno mal | **No cumplido**: ninguno incumple |

- **Estabilidad.** En las otras cuatro particiones, que comparten imágenes, no hay otro incumplimiento claro. Con certificado propio, el ahorro medio de las 30 combinaciones es del 5,5 % y en 11 se lee *más* que con el recorte fijo.
- **Lectura honesta.** El traslado suele funcionar en variaciones suaves y falla sin avisar en alguna. T1 dice qué no se puede *prometer*, no que siempre vaya a ir mal.
- **Lo que no cuenta.** Son píxeles. No descuento las sumas para decidir si parar, que el recorte fijo no necesita, así que el saldo real es peor. Los 600 casos de certificar los pagan ambos métodos.
- El programa avisó de divisiones por cero. Lo repetí con otra forma de sumar y los resultados son idénticos ([verificacion.txt](verificacion.txt)).

## 4. Qué exigiría cada comprador
Las normas son CONOCIDAS; que decidan la compra es DEDUCIDO. No he hablado con ningún comprador.

### Fabricante de sensores, luces o cámaras
| Exige | Por qué | Qué habría que llevar |
|---|---|---|
| Seguridad y soporte durante la vida del producto | Ley europea de ciberresiliencia: aviso en 24 h desde el 11-09-2026 [13]. Lo principal se aplica desde el 11-12-2027, y debe revisar los componentes ajenos: actualizaciones, fallos conocidos, documentación [14] | Lista de componentes, plazo de soporte, contacto de fallos, código en depósito |
| Que no le cambie la responsabilidad | En automoción, una pieza genérica se entrega con «supuestos de uso» que **el integrador valida**; si no encajan, se rehace el análisis [15]. En seguridad industrial hay requisitos propios para programas ya existentes [16, visto en el buscador] | Hipótesis escritas y comprobables. Empezar **fuera** de funciones de seguridad |
| Que quepa y no obligue a rediseñar | Coste por unidad y chip fijado | Pocos KB, sin nube, con tiempo máximo conocido |
| Una frase que pueda imprimir | Desde el 27-09-2026 la UE prohíbe al vender a consumidores lemas ecológicos genéricos sin respaldo reconocido [17] | «N lecturas menos en estas condiciones», nunca «ecológico» |
| Cumplir el reposo | Límites de consumo en espera para equipos domésticos y de oficina, más duros en 2027 [18] | Ayuda solo si el recorte deja **dormir** al aparato: medirlo en su placa |

La idea de los «supuestos de uso» encaja con nuestro certificado: es una pieza genérica con hipótesis que valida quien la integra. Es un formato que esa industria ya entiende.

### Empresa de IA
| Exige | Por qué | Qué habría que llevar |
|---|---|---|
| Calidad en **sus** pruebas | «99 % de acuerdo» no dice qué pasa en el 1 % restante | Riesgo por tipo de tarea, no solo la media (T2) |
| Comparación reconocida | MLPerf, división cerrada: casi siempre 97-99,9 % de la calidad de referencia. Permite cuantizar sin reentrenar; prohíbe podar pesos y guardar respuestas entre consultas [19] | Cuantización: comparable ahí. Omitir cálculos o reutilizar respuestas: en general, fuera de esa división |
| Ganar en dinero por respuesta | Los rivales son gratuitos y mejoran cada mes | Coste y espera, a igual calidad y con carga real |
| No parar su ritmo | Cada modelo nuevo caduca el certificado estadístico | Recertificación automática y barata |

### Gran tecnológica
| Exige | Por qué | Qué habría que llevar |
|---|---|---|
| Alta como proveedor | Microsoft exige controles de seguridad y privacidad **antes de empezar** a quien trate datos personales o confidenciales, con declaración anual y a veces auditoría independiente [20] | Que funcione dentro de su casa, **sin que salga ningún dato** |
| Algo que su equipo no haga | Ya optimizan solos [10][12] | Garantía independiente, no otro 2 % |
| Código que se entienda | Google destaca que su mejora era legible, fácil de depurar y de predecir [10] | Verificador corto, abierto y reproducible |
| Vuelta atrás inmediata | Un fallo afecta a millones | Modo sombra, interruptor y alarma |

## 5. Las objeciones que harán
| Objeción | Respuesta honesta hoy |
|---|---|
| «¿Cuánto baja mi factura?» | No lo sabemos. Hay que medirlo en su contador |
| «Mi ingeniero lo hace con una regla fija» | A menudo es verdad: aquí el recorte fijo empató o ganó en 3 de 6 aparatos |
| «¿Y si cambia el sensor o el modelo?» | El certificado estadístico caduca. El exacto sigue si se cumplen sus hipótesis |
| «¿Quién paga si falla?» | **Sin resolver.** Hace falta contrato y probablemente seguro |
| «¿Vuestra alarma avisa?» | No siempre: en una prueba previa del núcleo no saltó con un 3,44 % de fallos frente al 1 % prometido ("../../CORRECCIONES.md"). **Bloquea la venta hasta arreglarlo** |
| «¿Demostráis que no hace falta más?» | En problemas cerrados, sí. En «¿es buena esta respuesta?», no |
| «¿Y si os compran u os cerráis?» | Fundada (sección 1). Formato abierto, verificador del cliente y código en depósito |

## 6. Qué producto queda
**«Certificado de información suficiente»**, con tres piezas:
1. **Ficha abierta y firmada:** decisión, hipótesis, suficiencia (exacta o con riesgo), minimalidad (sí, no o desconocida), versión y caducidad.
2. **Verificador pequeño**, que el cliente ejecuta sin fiarse de nosotros. Esto es lo horizontal.
3. **Adaptador y certificación por sector.** Esto no lo es, y hay que cobrarlo aparte.

**Orden (CONJETURA):** primero un equipo de IA, con datos ya guardados y sin tocar producción. El fabricante, después y con un socio. La gran tecnológica, al final: es la que menos nos necesita.

**Puertas antes de gastar más.** Los umbrales son juicio mío:
- La parte que tocamos es ≥ 20 % de una factura que alguien paga. Para prometer un 50 % tendría que ser ≥ 50 %, *aunque la elimináramos entera*.
- Ganamos ≥ 20 % a la mejor regla fija, descontado todo.
- El ahorro supera el coste de certificar todas las variantes durante su vida.
- Tres compradores aceptan pagar un piloto. Si ninguno de diez acepta, parar.

## 7. Hasta dónde no se llega
- No hay certificado estadístico universal: lo impide T1.
- No hay garantía por cliente a partir de una media: lo impide T2.
- No hay ahorro de energía deducible de las lecturas sin medir el aparato.
- No hay certificado de fidelidad que arregle un sistema que ya decide mal.

**Abierto:** qué hipótesis comprobable y barata permitiría reutilizar un certificado entre aparatos; cuánto cuesta de verdad cada recertificación; si alguien pagaría solo por la garantía; reglamento europeo de IA, patentes, seguros y normas de cada sector, sin revisar.

## Fuentes
Leídas con extractor automático, salvo indicación.
1. [Globes, cierre de Granulate](https://en.globes.co.il/en/article-intel-closes-granulate-lays-off-dozens-1001492599)
2. [ChatForest, cierre de OctoAI](https://chatforest.com/reviews/octoai-nvidia-acquisition-inference-api-sunset/). Secundaria; GeekWire y HPCwire no dejaron leer
3. [DeepSparse, aviso en su repositorio](https://github.com/neuralmagic/deepsparse)
4. [Qualcomm, compra de Edge Impulse](https://www.qualcomm.com/news/releases/2025/03/qualcomm-to-bolster-ai-and-iot-capabilities-with-edge-impulse-ac)
5. [Brandon y otros, 2022](https://bfi.uchicago.edu/wp-content/uploads/2022/09/BFI_WP_2022-132.pdf). Leído el resumen y pasajes sueltos del PDF
6. [NIST, factor de potencia](https://www.nist.gov/node/402761)
7. [Lighting Controls Association, sobre un estudio con 30 entrevistas](https://lightingcontrolsassociation.org/?p=16171)
8. [Dolby, informe anual 2025](https://www.sec.gov/Archives/edgar/data/1308547/000130854725000007/dlb-20250926.htm). Solo visto en el buscador
9. [Zstd](https://en.wikipedia.org/wiki/Zstd). Solo visto en el buscador
10. [Google DeepMind, AlphaEvolve](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/). Cifras de la propia empresa
11. [Departamento de Energía de EE. UU., guía de medida 5.0](https://www.energy.gov/sites/default/files/2024-10/mv_guide_5_0.pdf). Leídos los pasajes citados
12. [Meta, Strobelight](https://engineering.fb.com/2025/01/21/production-engineering/strobelight-a-profiling-service-built-on-open-source-technology/). Estimación de la propia empresa
13. [Comisión Europea, avisos de la ley de ciberresiliencia](https://digital-strategy.ec.europa.eu/en/policies/cra-reporting)
14. [DLA Piper, componentes de terceros](https://www.dlapiper.com/en/insights/publications/2026/11/cyber-resilience-act-due-diligence-obligations-for-third-party-components). Análisis de un despacho
15. [Renesas, piezas fuera de contexto en ISO 26262](https://www.renesas.com/en/blogs/renesas-functional-safety-support-automotive-3-applying-iso-26262-standard-seooc-software)
16. [IEC TS 61508-3-1](https://webstore.iec.ch/en/publication/25410). Solo visto en el buscador
17. [Mayer Brown, Directiva 2024/825](https://www.mayerbrown.com/en/insights/publications/2026/10/the-eu-directive-on-empowering-consumers-for-the-green-transition-two-years-on-what-it-requires-and-where-the-member-states-stand). Sin medida notificada por España en octubre
18. [Comisión Europea, consumo en espera](https://energy-efficient-products.ec.europa.eu/product-list/standby-networked-standby-and-mode_en)
19. [MLCommons, reglas de inferencia](https://raw.githubusercontent.com/mlcommons/inference_policies/master/inference_rules.adoc)
20. [Microsoft, gestión de proveedores](https://learn.microsoft.com/en-us/compliance/assurance/assurance-supplier-management)

Archivos: [prueba.py](prueba.py), [cuentas.py](cuentas.py), [salida.txt](salida.txt), [resultados.json](resultados.json), [verifica.py](verifica.py).
