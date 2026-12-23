# Interacciones XIX
Python 3.12, pandas 2.2.3, numpy 2.3.5, scikit-learn 1.8.0. Ejecutar python xix.py. log.txt contiene resultados de referencia. agua.csv y XVIII.md documentan la base anterior. El mismo histórico de XVIII se reutiliza, sin validación externa. Precios históricos y datos reales de distintas fuentes. Ningún gasto ni ahorro se ha verificado con facturas. Se excluyen costes de sensores auxiliares, espera, muestras, permisos, integración y software. No retirar pruebas obligatorias.

## Protocolo
Alerta principal si se cumple al menos uno de cuatro criterios experimentales de XVIII. Mismos días, misma partición y evaluación de la alerta por día, no de todas sus causas. Frente al mínimo de tres estrategias de XVIII y XVIII predictivo. No hay evaluación de software comercial. Los códigos de salida exacta se reconstruyen a partir del coste de parada y el último test si corresponde. Si falta un resultado, la regla queda sin certificar. Fuentes y precios de agua en XVIII.md.
1. Objetivo adicional compartido. Calcular tres umbrales del recuento en una muestra. Tras tres positivos ya se conoce la salida de los tres. En otro caso se usa el cuarto test. Se minimiza sobre 24 órdenes en desarrollo. Comparar con tres órdenes separados y con un único panel. Cambia la pregunta, no sumar con el objetivo principal.
2. Pareja inicial pH y sólidos en paralelo, después DQO y DBO secuenciales. No hay descuento inventado.
3. ExtraTrees predice probabilidad de superar cada criterio de demanda de oxígeno desde señales de proceso. Se mide si alcanza el corte, salvo que haya alerta previa. Si se omite una medida se supone negativa. En auditoria.csv están los falsos negativos.
4. Transferencia temporal del orden entrenado solo en la primera mitad de desarrollo.
5. Precios por envase de CIBO en CHF aplicados a los 374 registros. Se comparan cuatro inventarios vacíos y uno compartido, un envase por referencia, sin caducidad, consumo limitado ni reposición. Se normalizan dos alias. Mismo total de ensayos. El ahorro de 3359,90 CHF se divide por 5612,20 más todo gasto común para calcular la fracción del presupuesto total. Con otra estrategia de inventario único idéntica no hay ventaja. No se comparan objetivos de primer acierto.
6. Árbol de profundidad 4 y mínimo 20 ejemplos por hoja. Solo se propone omitir si la hoja nunca tuvo alertas en desarrollo. No encontró exclusiones útiles. Esto por sí solo no garantizaría el futuro.
Combinación prioritaria. Las siete señales se reutilizan para ordenar los cuatro ensayos mezclando probabilidades históricas y bosque con pesos 0, 0.5 y 1. Solo se detiene al probar una alerta o verificar todos los negativos. Para el objetivo principal 124 días negativos requieren los cuatro tests sin restricciones deterministas. Incluso dando gratis todos los positivos, esos negativos cuestan 6820 o 9920 USD, por encima del 30% de las referencias. La cota más ajustada de XVIII exige además el positivo más barato de cada día con alerta. No es una imposibilidad con nuevos sensores certificados.
## Anterioridad
https://patents.google.com/patent/CN118427077A/en
https://patents.google.com/patent/CN102854296B/en
https://arxiv.org/abs/2208.03810
https://pubs.rsc.org/en/content/articlehtml/2024/dd/d4dd00225c
La selección secuencial, medición virtual y compra por coste tienen antecedentes. No se acredita novedad ni libertad de operación. Antes de plantear solicitud, identificar un mecanismo técnico específico y evaluar reivindicaciones en las jurisdicciones de interés.
