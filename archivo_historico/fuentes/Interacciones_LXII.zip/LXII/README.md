# Interacciones LXII • informe privado

La pregunta comercial es si merece la pena elegir el contexto antes de invocar a un generador. El resultado más replicable es que la selección adaptativa por pregunta reduce aproximadamente a la mitad la entrada en un banco con diez documentos precargados. La superioridad sobre alternativas sencillas y la rentabilidad comercial siguen pendientes.

**Qué se ejecutó.** Selección supervisada por documento y por parejas, expansión desde dos documentos, calibración, generación real con google/flan-t5-small en CPU, biblioteca oficial de LLMLingua-2 en un subconjunto, control limitado a 512 posiciones, sensibilidad económica y un SDK. El estudio usa la validación en inglés de 2WikiMultiHopQA. HotpotQA es una repetición histórica. No hay acceso GPU en este entorno ni inferencia facturada. Ninguna prueba con GPT, Claude o un 7B generativo. El nombre LXII se refiere a esta rama de selección. El resto de LXI queda preservado aparte.

## Evidencia

Se mantuvieron todos los títulos anotados en 5.052 de 5.076 preguntas distintas. El consumo de entrada pasó de 5.222.281 a 2.567.574 tokens, un 50,83 % menos. El conjunto descriptivo reúne tres tramos sin cambiar la política. Se generaron respuestas únicamente en un subconjunto. Si el cliente exige la mitad de tokens en cada pregunta, el objetivo falla en 2.281 casos. No se evitan las consultas al índice de origen porque el selector lee los documentos completos.

## Calidad generativa

El generador produce hasta doce tokens nuevos por pregunta, de forma voraz. Se cuenta coincidencia exacta tras normalizar artículos ingleses, puntuación, mayúsculas y espacios. F1 mide solapamiento de palabras. Las respuestas breves, los alias y la pérdida de caracteres de un tokenizador pueden cambiar la coincidencia. No hay un juez semántico externo. Identificar un título de apoyo no demuestra que la respuesta sea correcta.

El primer centenar fue el bloque principal para generación. La réplica consecutiva se decidió después de saber que la reducción de entrada en ese centenar era del 49,97 %. Por eso la cifra de 150 preguntas se debe leer como descriptiva. No se debe cambiar el tamaño del ensayo para presentar una victoria confirmatoria. La reducción de entrada incluye la instrucción y la pregunta, y los tokens de salida figuran por separado. El tiempo de CPU recoge generación completa, tokenización y decodificación, más el procesamiento del selector del SDK en una repetición independiente. No incluye carga inicial de pesos ni tiempos del índice. Las estrategias con prompt idéntico reutilizan la misma salida y se imputan los mismos segundos de generación al simular cada política por separado. La CPU se comparte con otros procesos. No es una medición de energía ni una promesa de latencia.

El modelo tiene 512 posiciones nominales. T5 aceptó entradas más largas sin truncar en la corrida principal. En el primer centenar 95 prompts completos y 38 híbridos excedían esa longitud. Es posible que el recorte beneficie precisamente a este modelo pequeño. Limitando ambos a 512 y preservando el sufijo de respuesta, el consumo fue de 50.651 frente a 37.875 (25,22 % menos) y los aciertos 20 frente a 30. El comparador truncado puede excluir información. Ese control no reproduce la garantía de conservar títulos.

| Bloque | Entrada completa → LXII | Ahorro | Aciertos completos → LXII | Ganados / perdidos |
|---|---:|---:|---:|---:|
| 100 iniciales | 102.966 → 51.515 | 49,97 % | 22 → 31 | 11 / 2 |
| 50 posteriores | 52.344 → 24.897 | 52,44 % | 11 → 15 | 7 / 3 |
| Conjunto descriptivo | 155.310 → 76.412 | 50,80 % | 33 → 46 | 18 / 5 |

El F1 medio subió de 29,64 a 39,20 sobre 100. Con las salidas incluidas se pasó de 156.148 a 77.171 tokens, un 50,58 % menos. El intervalo bootstrap pareado exploratorio de la diferencia de exactitud es de +2,67 a +14,67 puntos porcentuales en 150. Se remuestrean preguntas como si fueran independientes y no se corrigen las decisiones exploratorias. En las 50 posteriores el intervalo es −4 a +20 puntos. No acredita no inferioridad reproducida al margen de un punto. Solo acertó 46 de 150 el mejor de los dos, un nivel insuficiente para desplegarlo como asistente.

Los 150 conservaron los títulos. En 5502 el nombre de nacimiento de la reina Sonja coincide con la persona, pero la regla exacta lo penaliza. En 5591 la salida sí se invirtió de yes a no. En 5606 se sustituyó Le Plessis-Bouchard por Graz y en 5616 y 5627 se devolvieron títulos diferentes. Ver paired.csv. Los cinco casos se mantienen como pérdidas estrictas. La evidencia completa no impide que una respuesta cambie.

## Recursos y rentabilidad

Los 150 casos consumieron 1.000,47 frente a 574,81 segundos acumulados de proceso (42,55 % menos, incluidos 4,93 de selección). No son segundos de reloj. En un escenario de 2 USD por millón de tokens de entrada, 8 por millón de salida y 1 por hora de CPU del selector, sin caché ni otros costes diferenciales, se pasaría de 0,3173 a 0,1603 USD. Margen de 0,1571 USD en 150 preguntas antes de errores, integración y operación. Si se imputase coste a las cinco pérdidas sin dar crédito por los 18 aciertos nuevos, bastarían unos 0,0314 USD por pérdida para anularlo. Si el sistema original tuviera un 80 % de entrada cacheada con descuento del 90 % y el nuevo perdiera toda esa caché, habría un sobrecoste de 0,0666 USD. No son tarifas de proveedor ni facturas reales.

La calculadora Costes.html y sensitivity.csv usan el primer centenar y permiten cambiar supuestos. paired.log contiene las sensibilidades de ambos bloques y del total. No se combinan el coste de generar localmente y el de comprar esa misma generación por API. Las diferencias de CPU pueden reflejar carga de la máquina y longitudes de decodificación.

## Competidores y decisión

En las 20 preguntas comunes, LLMLingua-2 oficial BERT multilingüe con rate 0,5 usó 9.964 tokens y acertó dos. El híbrido usó 7.708 y acertó cinco. Con todo se usaron 20.436 y se acertaron tres. El control individual al límite del híbrido también obtuvo cinco con 7.708. El compresor oficial se probó en FP32 tras fallar en BF16, el generador fue siempre el mismo. Hubo un aviso de longitud del tokenizador de Microsoft durante la segmentación y se obtuvieron las 20 salidas. Solo se evaluó esta configuración. Los 20 casos pertenecen a los 100 iniciales y su tasa de aciertos completa es especialmente baja. No declarar superioridad general. En los 100, el control que recibe el presupuesto del híbrido empató a 31 aciertos y usó siete tokens menos. El individual con su propio umbral obtuvo 30 y usó 60.701. No se reprodujeron Adaptive-RAG, CAS ni TRAQ completos. En 2Wiki sobre 1.076 consultas una variante APS local superó levemente al híbrido en cobertura y tokens.

La hipótesis a validar es si escoger cuánto contexto enviar por pregunta aporta valor frente al sistema instalado y un controlador individual autónomo. La recomendación es un piloto en sombra, sin prometer ni vender una garantía de calidad. La búsqueda de antecedentes desaconseja una solicitud amplia hoy. No se ha compartido la investigación externamente.

## Guía de lectura

- Resultados.md y stats.log comparan evidencia, transferencia y controles. Teoria.md demuestra los límites.
- paired.csv, paired.log, quality.csv, disagreements.csv, capped.csv y official.jsonl contienen la evaluación generativa. quality.csv incluye los 100 iniciales y el comparador de 20. paired.csv cubre los 150.
- Guia.md, sdk.py, cli.py y mix.json permiten probar el selector local. Costes.html muestra hipótesis editables.
- Piloto.md e IP.md detallan la evaluación empresarial y los antecedentes. Las pruebas se realizaron con ayuda de IA. No existe revisión externa de LXII.
