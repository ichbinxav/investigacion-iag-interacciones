# Interacciones LIII · Informe maestro privado

**Decisión.** Hay un resultado matemático concreto y dos prototipos útiles para un piloto. No hay evidencia suficiente de ahorro industrial neto, novedad mundial, licencia vendible o un clasificador universal. El coste de la comprobación sigue siendo la incógnita comercial decisiva.

## Resumen ejecutivo

1. **Descubrimiento.** La misma matriz local de 56 sumas admite un umbral suficiente de 8,818ε frente al 11,619ε anterior. Mejora de la prueba, no cambio de sensor. No permite colisiones módulo 16.
2. **Posible originalidad.** El testigo espectral con igualdad, la cota binaria mediante desplazamiento y la adaptación de pesos para rechazar verificaciones físicamente imposibles son candidatos a revisión. No son tres invenciones demostradas.
3. **Conocido.** Rango tras borrados, proyecciones aleatorias, validación cruzada, órdenes por energía, parada secuencial y umbral por bloques tienen precedentes.
4. **Prueba matemática.** Mínimo del autovalor de Gram firmado tras ocho borrados igual a 26−2√57. Constante binaria óptima pendiente. El riesgo de aceptar soporte equivocado de la política 43+13 es ≤0,098913 % por intento bajo amplitudes 80–120ε, señal estable, hasta cuatro averías y controles frescos.
5. **Reproducción.** Inventario historia/README.md. Recuento de LII sobre 45.032 imágenes y repetición desde brutos de 1.500 del ensayo de picos. No se completó el replay de todos los píxeles desde cero por interrupción del proceso. LIII sí volvió a leer los tres archivos para las nuevas alarmas. No se reentrenaron redes externas.
6. **Victoria.** En 29 escenas CAVE y 21 bandas se reduce el RMSE global medio el 27,8 % frente al fijo LII. Las escenas con al menos una banda mala bajan de 20 a 11. Comparación exploratoria en el mismo archivo.
7. **Derrotas.** QR con regresión ridge y 28 objetos de calibración logra 0,002290 frente a 0,003013 y cuatro escenas malas. La parada sin errores locales observados requiere 885 de 899 bandas. En gases la potencia pierde frente al orden natural si se cobra calibración nueva.
8. **Óptimo.** 26–27 sigue abierto con la restricción de Walsh. El exceso es como máximo 3,85 % para esa familia y detección de tres cambios. Con medidas reales ideales se obtienen 23 para detección y 38 para reconstrucción de 15 cambios con cuatro fallos y sin ruido de fondo. No se ha certificado cercanía al mínimo general con ruido.
9. **Implementación.** Las sumas binarias, la selección espectral por software y la lectura de indicadores locales pueden ensayarse en dispositivos compatibles. Hace falta verificar pesos, saturación, coste de recarga y ruido. Las 56 sumas de 43+13 pueden requerir hasta 155 subexposiciones por estado.
10. **Economía.** Ningún euro de ahorro neto realizado. Se reprodujeron el saldo temporal retrospectivo favorable del 9,97 % en Glasgow y el escenario de pagos evitables de 235,50 USD en CIFAR-10H. Sin nueva validación de transferencia. No hay facturación real ni contador de energía.
11. **Protección.** Evaluar una realización técnica que mantenga los controles dentro del presupuesto con un sensor concreto. Reservar los detalles hasta comparar reivindicaciones con un especialista.
12. **Artículo.** El manuscrito se centra en el problema espectral. Se debe revisar la novedad y verificar el argumento externo antes de divulgar.
13. **Producto.** Ofrecer una evaluación de compatibilidad y coste en modo observación. SDK en Python experimental, sin controladores de equipos ni garantía de producción.
14. **Descartar.** Equipos de lectura simultánea con coste fijo, máximos obtenidos después de cargar todos los píxeles y aplicaciones críticas sin alternativa segura ante abstención.
15. **Primera licencia.** Exige validar el coste incremental, el error por objeto y la tasa de abstención contra un control sencillo, documentar permisos y cerrar un piloto remunerado con datos del cliente.

## Ensayo decisivo de protección

Mismos archivos y umbral ≥0,90 de LII. Se reutilizan 21.146.432 proyecciones para RMSE ≤0,05. Se añade un operador distinto de máximo por bloque contiguo. Es una simulación con acceso a valores digitales exactos. La alarma significa existencia de un pico, sin prometer su localización o reconstrucción. No hay calibración óptica nueva. En los 45.032 archivos cada variante dio la misma alarma que el barrido completo.

| Control adicional | Consultas extra | Saldo frente a 46.112.768 píxeles, a coste unitario |
|---|---:|---:|
| Directo guiado LII | 17.377.018 | +16,46 % |
| Directo en orden natural | 30.784.350 | −12,62 % |
| Máximo de 16 | 1.933.833 | +49,95 % |
| Máximo de 64 | 491.669 | +53,08 % |
| Máximo de 256 | 132.097 | +53,85 % |
| Máximo global | 45.032 | +54,04 % |

La mejora cambia las operaciones permitidas. No se llegó al 40 % conservando únicamente el acceso individual anterior. Si el máximo de 64 requiere 64 lecturas independientes y se cobran todos los bloques, se gasta un 14,10 % más que la referencia. Si el instrumento ya produce el máximo global, el control más sencillo gana. Tampoco se logra el objetivo en cada población. El nuevo ensayo de 1.797 dígitos, ampliados de 8×8 a 32×32 por repetición, usa 931,46 operaciones en promedio con bloques de 64. Son solo 9,04 % menos, RMSE máximo 0,02706. No son 1.024 valores independientes ni implica un ahorro sobre adquirir los 64 píxeles nativos. El primer intento del ensayo fue interrumpido y la repetición redujo memoria manteniendo enteros de ocho bits para los tres archivos originales.

En UCI Gas Sensor Array Drift se evaluaron 13.465 registros de nueve lotes. La decisión digital coincide siempre con inspeccionar las 128 características. El orden natural lee 14,13 campos, el aleatorio 35,11 y el de potencia 11,27. Se confirmó que no hay igualdades en el umbral. No son mediciones físicas independientes. El barrido de 1.048.576 posiciones sin positivos en bloques de 64 tardó aproximadamente 0,20 s y el proceso alcanzó 50.680 KiB de memoria residente máxima incluyendo el ensayo de gases. Es una ejecución local de software, no latencia de hardware.

## Localizar 15 cambios

A igualdad de 56 sumas nominales, en la comparación de 1.200 señales LII obtuvo 421 mapas correctos aceptados y LIII 515. En la nueva semilla LIII confirmó 552/1.200, con 648 abstenciones, cero mapas erróneos aceptados y un único acierto aceptado en 300 casos con sustituciones iniciales de bajo nivel. El máximo error de amplitud observado en aceptados fue 2,342ε. La cota de aceptación incorrecta por intento no implica riesgo entre aceptados menor de 0,1 %. El límite unilateral al 95 % con 552 aceptaciones independientes y cero errores sería aproximadamente 0,54 %. No se alcanzó el 95 % de cobertura. Comparadores y efectos de selección en sparse/README.md.

## Inventario y reproducción

El ZIP contiene LIII y una copia de LII. El fichero Git bundle incluye los originales consolidados hasta L, la incorporación de LI y LII y los cambios LIII. Se preservan las ramas originales disponibles de XLIV a XLVI. No se reconstruyó historial que no estuviera en los originales. Para extraer el repositorio usar git clone Interacciones_LIII.bundle proyecto. Los ficheros de LIII están bajo LIII en Git y directamente en la carpeta principal del ZIP. En un clon, ejecutar las pruebas desde LIII con el enlace relativo a LII. Usar Python 3.12 y requirements.txt, leer repeat.sh y las notas de cada carpeta. No se incluyen los brutos externos. El lanzador conjunto requiere descargarlos primero. Los módulos se ejecutaron por separado. No existe prerregistro independiente ni revisión humana externa. No se contactó a terceros ni se publicó nada. El proyecto fue elaborado con asistencia de IA.

El archivo de auditoría histórica resume los controles selectivos por versión y las interrupciones. CAVE, gases, imágenes, votos y mapas miden objetivos distintos. No sumar sus ahorros. El SDK expone un planificador para máximos con costes y probabilidad de bloque positivo homogéneos, una función de costes y un controlador con abstención. Para imágenes ortogonales se usa el módulo recycle en Core. No hay un único adaptador universal de hardware. Las dependencias y permisos requieren revisión antes de distribución. No hay comparativa nueva completa con AdaHSI, SASSI, HUE-AD, Google, CertainSync, Rateless IBLT, DFAN-HAD, JLSAE o Info-Greedy. Los antecedentes no cuentan como ejecuciones.

## Matriz final de objetivos

| Objetivo | Estado | Evidencia y comparación | Hipótesis y límites | Valor científico / industrial | Siguiente prueba |
|---|---|---|---|---|---|
| 1. 26 o 27 | Parcial | codes/new4.log y verify.py | Quedan ramas 6 y 8, sin certificado SAT | Reducción finita / alcance estrecho | Completar con verificador independiente |
| 2. Constantes | Conseguido para Gram | spectral/run.txt, 8,818 frente a 11,619 | Radio binario óptimo abierto, clases distintas | Lema exacto / sensibilidad | Acotar radio real |
| 3. Límites | Parcial | Optimalidad, 23 y 38 | Lineal ideal | Fundamento conocido / requisitos | Estabilidad por diseño |
| 4. Localización | Parcial | sparse/summary.csv, 515 vs 421 | Siete niveles, señales grandes | Adaptación / coste de rechazo | Fallos de amplitud baja |
| 5. Cobertura y riesgo | Refutado para la política ensayada | 552/1.200, 46 % | Riesgo conjunto, no condicional | Límite / falta cobertura | Réplica por estrato |
| 6. Máscaras físicas | Parcial | Optimalidad, 155 planos | Sin instrumentación propia | Contabilidad / filtro de equipos | Cronometrar patrones |
| 7. Residuo | Parcial | Certificacion, extensión por singular mínimo | Requiere control realizable | Cota / incertidumbre | Ensayo no ortogonal |
| 8. Picos | Parcial | blocks.log, 53,08 % vs 16,46 % | Operador adicional | Coste de garantía / umbral | Medir máximo en sensor |
| 9. Parada <1 % | Pendiente | CAVE 0/29 con 885 bandas | Reutilización y tamaño | Límite de inferencia / riesgo | ≥299 paradas IID sin fallo |
| 10. Calibración | Parcial | gas.log y Glasgow | Dependencia del objeto | Sesgo / amortización | Lotes nuevos |
| 11. Reparación voraz | Pendiente | L/greedy.csv, empate previo | No superada | Control negativo / sin ventaja | Banco común nuevo |
| 12. Competidores | Parcial | cave/results.csv, pierde ante QR entrenada | No igual acceso previo | Comparación / frontera | Implementaciones externas |
| 13. Coste neto | Pendiente | Economia y calculadora | Sin factura real | Sensibilidad / decisión | Piloto con contadores |
| 14. Bancos | Parcial | CAVE, Glasgow, UCI | Dos ópticos y uno de campos derivados | Diversidad / sin validación prospectiva | Tercer equipo controlado |
| 15. Originalidad | Parcial | Originalidad y spectral | Sin prioridad acreditada | Candidato / sin exclusividad | Revisión de literatura especializada |
| 16. Core | Parcial | control.py y recycle.py | Operaciones distintas | Modular / experimental | Integrar controlador de equipo |
| 17. SDK | Parcial | test.log, 11 comparaciones DP | Sin GPU ni banco de producción | API / prototipo | Integración externa |
| 18. Validación externa | Parcial | Manuscrito y pilotos | Preparados sin ejecutar externamente | Replicación / admisión | Revisor independiente |
| 19. IP | Parcial | IP, documentos anteriores | Sin dictamen ni libertad de operación | Delimitación / riesgo | Búsqueda profesional |
| 20. Aplicaciones | Parcial | Industrial, sin clientes confirmados | Sin oferta pagada | Hipótesis / filtro de integración | Verificar disposición a pagar |
