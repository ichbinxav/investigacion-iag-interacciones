# Interacciones XVII · Cost Intelligence
Fecha 21 de diciembre de 2026. Investigación exploratoria. Código y experimentos retrospectivos con resultados publicados. No se realizaron ensayos en un laboratorio ni se midieron facturas o energía de clientes.

## Reproducción
Entorno Python 3.12. Ver requirements.txt. Ejecutar desde el directorio descomprimido:
```bash
python preparar.py
python anteriores.py
python cribado.py
python campanas.py
python cartera.py
python mezcla.py
python descubrimiento.py
python materiales.py
python teoria.py
```
Los NPZ ya preparados permiten omitir preparar.py. Se distribuye una reducción de las siete columnas de química necesarias, no el CSV original de 41 MB. Los CSV de resultados incluyen todos los intentos, omisiones y casos sin solución. Los ciclos con diferentes semillas no son nuevas observaciones. Los resultados pueden variar mínimamente entre arquitecturas y versiones de bibliotecas. El archivo antecedentes registra los ZIP I-XVI, sus hashes y notas extraídas. El código reutiliza las tablas de XV-XVI, la lógica de consulta de XIV-XVI, la programación dinámica de XII y las restricciones exploradas en I-XI. No implica que todo código previo haya sido ejecutado otra vez. Se incluyen resultados de la iteración XVII.

## Objetivos diferentes
A. Detectar TODOS los eventos de un conjunto. Cribado sólo descarta filas cuya etiqueta predice negativa; si no hay validez externa de la regla, volver a inspección completa. Ninguna alarma crítica ni prueba obligatoria se elimina.
B. Encontrar UNA solución viable, p.ej. una receta con rendimiento >=70. La etiqueta de cada consulta se revela en la simulación de búsqueda. Parar al primer éxito medido. Si no existe ninguno se prueban todas las alternativas del archivo. Otros candidatos positivos no se identifican y no se presume que la solución hallada sea óptima. Ese objetivo permite un ahorro mucho mayor incluso con orden aleatorio. Comparar ambos objetivos por separado.

## Criterios de validación
Química HTE: 27.497 reacciones de ocho fuentes. Entrenamiento excluye JNJ 2024, Merck 2025 y Roche 2023. Roche calibra; JNJ (11.328) y Merck (4.204) evalúan. Ninguna de sus tuplas exactas de cinco SMILES aparece en desarrollo+calibración. Esto no descarta similitudes, equivalentes no canonizados o diferencias de procedimientos. No se incluyen Source, producto objetivo, Yield ni splits originales en predictores. Fingerprints Morgan 128 bits por componente y recuentos de átomos. Criterio experimental >=70%. Primer hit JNJ: grupos por par reactante, mínimo 10 filas, 312 grupos/8.448 candidatos, 20 grupos con éxito, 292 sin éxito. No se excluyen grupos sin solución. La selección de grupo por tamaño no usa rendimiento; no se extrapola a grupos menores de 10.
SECOM: 1.567 unidades, orden cronológico por fecha y hora, 40/25/35%. Etiqueta de fallo de la fuente. Las características son medidas de sensores anonimizados; se desconoce cuándo y cuánto cuesta obtener cada una y si su disponibilidad es anterior al test final.
Agua: 527 días, 509 con DQO de salida disponible. Orden cronológico; 40/25/35%. Indicador DQO de salida >100, elegido para el experimento, no un límite reglamentario. Auxiliares aguas arriba; no usa medidas de salida ni ratios de rendimiento.
Hormigón: 1.030 filas ya estudiadas en V; test edad >=56 días. Ningún positivo (resistencia <20 MPa) en test; resultado no informativo para detección de raros.
Matbench: 312 aceros (>=1800 MPa), 4.604 bandas prohibidas experimentales (1-2 eV), 5.680 formadores de vidrio (sí). 8 clusters KMeans por composición, uno de test, otro calibración, otros entrenamiento. No es validación por laboratorio o fecha. Cada fila es test una vez en cribado. En descubrimiento cada cluster es un espacio de alternativas; no necesariamente un objetivo de diseño industrial natural. El optimizador secuencial elimina candidatos consultados y ajusta log-odds de cercanos tras resultados negativos. Repeticiones sólo para empates/azar. Son problemas definidos por el investigador.

## Costes
Cribado: cada etiqueta final vale una unidad monetaria. Precio de auxiliares 2% por fila + 5% de las filas que llegan a segunda etapa para cascada. El coste fijo del piloto no se conoce, por tanto no se ofrece como beneficio neto de una empresa. Se incluye un escenario penalizado con 100 veces el precio del test por falso negativo y un escenario que incluye el coste de todas las etiquetas de desarrollo. Reglas y selección de clasificador por validación interna, corte por menor probabilidad de positivos de calibración. Guardias 5% usan un umbral de tamaño m bajo supuestos IID, pero por cambio de dominio se fuerza lectura de etiquetas de química. Temporalidad tampoco garantiza IID. Aquí todas las guardias hicieron lectura completa.
Descubrimiento JNJ: 50 USD/ensayo como escenario orientado por tarifas públicas antiguas de HPLC, no coste real de la reacción. Sobrecoste modelado de 10 USD por campaña más 1 USD por consulta para métodos aprendidos. Random no tiene ese gasto. Matbench: 100 USD/ensayo supuesto, 25 USD/campaña más 2 USD/consulta para métodos aprendidos. No es factura. Históricos ya disponibles.
Baumgartner: 374 reacciones experimentales, cuatro nucleófilos, uno retenido íntegramente para test por cada campaña. Criterio 70% definido antes de ensayar. Los cuatro tienen éxito posible. Precios por paquete en CHF publicados por CIBO, no cotización actual. Se contabiliza el primer uso de cada paquete (catalizador, nucleófilo, base, disolvente), sin stock inicial, sin valor de recuperación por sobrantes. Variantes de nombres de un mismo reactivo se unifican. Tarifa marginal hipotética de 25/100/250 CHF por ensayo que incluye materiales comunes, tiempo y análisis de forma simplificada. Modelos añaden 250 CHF/campaña y 2 CHF/ensayo; azar y barato en campanas.py no tienen ese gasto. La variante de cartera incluye coste del software incluso al seleccionar la alternativa barata. Los costes de generar el histórico, construcción y licencias reales, mantenimiento, seguridad, batch HTE, tiempos de sala, residuos, salarios y coste de oportunidad no se han medido. En química HTE los precios por pozo pueden ser muy inferiores; no inferir ahorros de consumo a partir de compra de paquetes. No se simula la compra en todos los ensayos (el paquete entra en stock una sola vez). Parámetros previsibles de receta; excluye rendimiento, conversión y tiempo de residencia real. Los grupos de validación son cuatro y la definición de nuevos métodos fue exploratoria. La selección de hiperparámetros/políticas en cartera y mezcla usa validación anidada de los tres grupos de desarrollo. No incluye el grupo externo para esa selección. Los resultados de mezcla no son una confirmación prospectiva de originalidad.
anteriores.csv: repricing de XVI retrospectivo con coste unitario 0,00001/0,001/1/100 EUR, coste de decisión 0,00005 EUR/fila, coste fijo ilustrativo 5.000 EUR/sector. No corresponde a precios reales. El índice universal XVI exige lectura inicial y datos inmutables.

## Qué se puede vender hoy
Prototipo de priorización de experimentos de I+D con ensayo de costes contra la estrategia real del cliente. Mantener el aseguramiento rutinario y las alarmas existentes. No certificar retiro de pruebas en fabricación. Fijar objetivo de rendimiento y presupuesto antes de pilotar; ejecución en sombra, ensayo comparativo prospectivo por campañas independientes; incluir coste marginal real por lote, horas de operador, precio de materiales con inventario, licencias, comprobaciones, confirmación física, éxitos no hallados, y comparar con random, BO, CIBO y software de cliente. No se ejecutó producto comercial AVEVA PI/AspenTech/Seeq ni biblioteca CIBO íntegra. Implementamos aproximaciones propias de GP, mejora esperada y coste. Los resultados no acreditan superioridad sobre esas plataformas.

## Fuentes
- Neves et al., Robust out-of-distribution prediction of Buchwald–Hartwig reactions, Nature Computational Science (2026), DOI 10.1038/s43588-026-01017-6. Datos https://github.com/schwallergroup/bh-hte-ood/blob/main/data/BH_HTE_Curated_Dataset_v20260219.csv
- Cost-informed Bayesian reaction optimization (2024). https://pmc.ncbi.nlm.nih.gov/articles/PMC11465108/ . Archivos https://github.com/lcmd-epfl/cibo/tree/main/misc/rev_1/data (baumgartner2019_compound_info.csv y baumgartner2019_reaction_data.csv).
- Matbench https://github.com/materialsproject/matbench ; datos https://ml.materialsproject.org/projects/matbench_steels.json.gz , matbench_expt_gap.json.gz , matbench_glass.json.gz; procedencia original en metadatos de Matbench.
- UCI: https://archive.ics.uci.edu/dataset/179/secom , https://archive.ics.uci.edu/dataset/106/water+treatment+plant , https://archive.ics.uci.edu/dataset/165/concrete+compressive+strength ; archivos ZIP públicos reducidos.
- Referencia de costes HPLC FY21, no tarifa actual ni costo real de estos conjuntos https://researchcores.partners.org/pharma/about .
- Ji y Carin 2007, Cost-sensitive feature acquisition and classification DOI 10.1016/j.patcog.2006.11.008.
- Angelopoulos et al. 2024, Conformal Risk Control https://proceedings.iclr.cc/paper_files/paper/2024/hash/f3549ef9b5ff520a7e41ff3cc306ab2b-Abstract-Conference.html .
- Snoek et al. 2012, Practical Bayesian optimization of machine learning algorithms. https://www.cl.cam.ac.uk/~ey204/teaching/ACS/R244_2017_2018/papers/snoek_nips_2012.pdf .
- PI Compression https://docs.aveva.com/bundle/pi-server-f-da-smt/page/1019169_1.html .
- Patentes anteriores de temática cercana (no análisis de reivindicaciones ni libertad de operación): https://patents.google.com/patent/WO2022051794A1/en , https://patents.google.com/patent/WO2021028111A1/en , https://patents.google.com/patent/EP4148520A1/en , https://patents.google.com/patent/US11017316/en .
Verificar licencias originales antes de redistribución pública o explotación de datos. El paquete se destina a reproducibilidad privada.
