# Interacciones IX · Reproducción

El informe incluye hipótesis, demostraciones y resultados. Trabajar desde una carpeta descomprimida, con escritura en ella y en la carpeta superior para las descargas opcionales. Ejecutar sin la opción -O de Python, ya que las verificaciones utilizan assert. Entorno del ensayo con Python 3.12, NumPy 2.3.5, SciPy 1.17, scikit-learn 1.8 y typst 0.15.2. SHA256SUMS enumera los ficheros originales. Verificarlo antes de regenerar los resultados.

## Comprobación mínima sin internet

Copiar únicamente verificar.py y certificado.npz en una carpeta y ejecutar allí `python3 verificar.py` con NumPy. Se esperan 2.049.280 minutos válidos, 4.971 valores revelados, 367 positivos y 25.979 huecos. El resultado indices.csv contiene posiciones desde cero, contando también las filas con huecos. Comparar con el CSV distribuido. Esta prueba supone auténticos los resúmenes y datos aportados. No valida el sensor ni las ausencias.

## Repetición del análisis

1. `python3 preparar.py` descarga opcionalmente el archivo de UCI en ../power7.zip, comprueba su huella y coteja potencia.npy. Se distribuye ya la serie transformada para poder omitir este paso.
2. `python3 minimo.py` genera minimos.csv y certificado.npz. Revisa cada resultado contra la serie completa y ejecuta la comparación exhaustiva en 24.541 ejemplos pequeños. La salida registrada se encuentra en minimos.txt. Los enteros de 64 bits se han dimensionado para las magnitudes de este ensayo. Al modificar escalas o longitud de bloques hay que comprobar desbordamientos.
3. `python3 verificar.py` reconstruye los índices del caso de 15 minutos y 8 kW.
4. `python3 picos.py` produce picos.csv. sum usa solo la suma, mom usa suma y suma de cuadrados, max lee todos los valores de bloques con máximo positivo. cap es la capacidad inicial de positivos con los dos momentos. Las tres estrategias conocen los huecos. Los resúmenes se forman antes de contar las consultas. No son pruebas de latencia o de ahorro de captación.
5. `python3 auditoria.py` usa SciPy y scikit-learn. Descarga Covertype y Hillstrom si faltan ../forest9.zip y ../hill9.gz, comprueba huellas y genera bosque.csv. En log.txt se conserva la salida de causalidad, cambio temporal y aprendizaje dirigido. real_remaining usa las etiquetas ocultas para evaluación posterior exclusivamente. Los recuentos en una ejecución concreta pueden depender de la versión de las bibliotecas. El control de error por muestreo se refiere a los puntos de auditoría fijados en el código.
6. `python3 compilar.py` recompila el informe con el paquete typst. Las tablas del manuscrito son estáticas.

## Procedencia

- G. Hébrail y A. Bérard, Individual Household Electric Power Consumption, UCI, https://doi.org/10.24432/C58K54, licencia https://creativecommons.org/licenses/by/4.0/ . De la columna Global_active_power se conserva el orden original y se convierten kW a W enteros redondeados, con -1 para ausencia. Una observación positiva equivale a un minuto con potencia activa media de al menos el umbral.
- J. Blackard, Covertype, UCI, https://doi.org/10.24432/C50K5N, licencia https://creativecommons.org/licenses/by/4.0/ . Se convierte la clase 4 en etiqueta binaria. Las 54 características de todas las filas se suponen disponibles. Se simula qué etiquetas se consultarían.
- Kevin Hillstrom, MineThatData E-Mail Analytics and Data Mining Challenge, https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html . Copia de scikit-uplift-data enlazada en auditoria.py. Los datos originales de clientes y parcelas se descargan por separado y no se redistribuyen aquí.
