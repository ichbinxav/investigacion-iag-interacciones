# Auditoría histórica LIII

Se preservaron originales. El repositorio de trabajo leído fue repoL, commit 323a62a747b8b103053b2fbb769a54f7625fa7ba, con padre XLIX 6eb9bd05568469f05d1df7d73f1342cca5ca01bf. originales.sha256 identifica los paquetes anteriores y tres bundles independientes. Los registros corresponden a nuevas ejecuciones en copias con Python 3.12. El inventario es selectivo.

| Versión | Evidencia y resultado comprobado | Límite |
|---|---|---|
| XLIV | Teoria/verify_game.py, check.cpp y prefix_check.py. Se reprodujeron las 42 filas exactas de checked.txt y 4 controles de prefijos. XLIV.log | Juego y certificado especificados en cada JSON. No se generaliza a todo n y f. |
| XLV | Public/verify45.py. Fracciones 323/270, 2909/2856 y 461/408 en tres juegos de recargo. XLV.log | El script hace sustituciones en el verificador de XLIV. No es una segunda prueba independiente. |
| XLVI | summarize.py recalculó RMSE en 2.713 imágenes, 77,3144 frente a 55,5908 en CNN completa. XLVI.log | Tablas existentes, sin reentrenar. |
| XLVII | audit.py comprobó 984 pares, respuesta mínima 0,5203252 para cambio de 512. verify.py comprobó igualdad entre las tablas de acceso limitado y denso. XLVII.log | No prueba ausencia de filtraciones en todo el procesamiento. |
| XLVIII | certify.py regeneró exactamente masks.csv y noise.csv. 120 filas para q=16. XLVIII.log | La pérdida de la fila de referencia puede producir errores correlacionados que el control no cubre. |
| XLIX | verify.py comprobó aritmética de los cuerpos y 200 menores aleatorios por diseño en seis familias y las decisiones de alarma archivadas. XLIX.log | Un muestreo de rangos no prueba todos los menores. Tampoco garantiza condicionamiento numérico. |
| L | validate.py, motor.py, localized.py. Contrastes, control de 1.024 localizaciones unitarias, radio 11,61895 y contraejemplo de cancelación. L.log | Restringido a cada geometría y canal. |
| LI | LI.py sobre fotones históricos, tabla LI_summary.csv idéntica. LI.log | Reducción de calibraciones de 25 a 2. Persisten fallos y dependencia por objeto. |
| LII | verificar.py y check.cjs superados. readout.py vuelve a sumar tablas. Se repitieron desde brutos la regla de Glasgow y el plan de pagos CIFAR-10H. LII_Glasgow.log y LII_CIFAR.log | Las doce paradas favorables de Glasgow, 37.760 segundos netos de exposición, se reproducen sobre el objeto ya visto. No hay validación independiente ni dinero ahorrado. |

readout.log recoge 45.032 imágenes, un ahorro del 54,14 % y del 16,46 % tras comprobar picos, los dos comparadores de 13,38 y 29,29 %, los multiplicadores de equilibrio de 2,181 y 1,359 y los 14.319 excesos de coste individual. Las 1.238 aceptaciones no contienen errores entre las 2.500 simulaciones de confirmación. El límite por intento se recalculó como 0,00452973138 y no equivale al riesgo entre aceptaciones.

## Repetición

Ejecutar bash run.sh RUTA_REPOL RUTA_LI RUTA_LII y bash extra.sh RUTA_LII DIRECTORIO_DATOS PHOTONS_ZIP desde esta carpeta con rutas absolutas y los entornos y dependencias de cada original. Para LI, colocar photons.zip en su directorio. En los registros status, XLIV y XLV necesitaron compilar check.so y se completaron al reanudar, paso incorporado a run.sh. El archivo status2 indica que el intento de volver a ejecutar peak.py completo fue terminado por el sistema. Las cuatro huellas de los datos coinciden. Para recontar sin repetir toda la simulación usar python readout.py RUTA_LII. Para contrastar el primer banco de cada conjunto usar bash partial.sh RUTA_LII DIRECTORIO_DATOS. Los tiempos pueden variar.

La nueva ejecución parcial de 500 imágenes por serie desde los brutos reprodujo costes, decisiones y errores en 1.500 imágenes, sin falsas alarmas ni omisiones finales. Véase partial.log. Es un subconjunto previamente utilizado, no una réplica independiente.
