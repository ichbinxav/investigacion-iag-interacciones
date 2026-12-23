# Interacciones XVI | Auditoría exploratoria

Ejecutar python ensayo.py y después python resumen.py. Versiones en ejecucion.txt. Los NPZ y frecuencias mensuales permiten repetir las pruebas sin descargar datos. XV.md documenta fuentes, definiciones y particiones anteriores. Los scripts de XV que menciona están en el paquete anterior. preparar.py permite regenerar auxiliares indicando el directorio de originales de XV y el CSV de nycflights13. No se incluyen originales completos. economia.csv contiene la línea base XV.

## Cribado sin índice previo

Una consulta abre la etiqueta de una fila. Todos los auxiliares se leen y se excluyen del recuento. El ensayo simula decisiones sobre etiquetas conocidas para validar omisiones. Se cuentan filas, no llamadas SQL ni tiempo. Los eventos son definiciones del estudio. Una suscripción bancaria o un vino de calidad ≥8 no equivalen a incidentes industriales.

comparacion.csv selecciona retrospectivamente por sector la menor cantidad de consultas entre alternativas con cero omisiones observadas, incluida XV. Si ninguna cumple, usa lectura completa. Es una selección optimista sobre los mismos datos, sin validación externa. pruebas.csv conserva también intentos fallidos. Los oráculos usan la respuesta y quedan excluidos. El nuevo modelo dispone de más variables que XV.

- Aviación usa horas reales y previstas de llegada. Ajusta la diferencia al día más cercano al retraso de salida, con revisión adicional si la salida ya lleva 180 minutos de demora. Solo auditoría posterior. La diferencia modular sin ajustar consultaba también llegadas anticipadas.
- Acero amplía en 50 % el máximo de área de manchas de desarrollo tras inspeccionar los errores. El margen es empírico.
- ExtraTrees usa 128 árboles, semilla 515, hojas mínimas de 2, 20 o 100 filas, primera mitad de desarrollo para ajuste y segunda para fijar el mínimo positivo de probabilidad. En joyería se prueba además revisar todo diamante de al menos 1,25 quilates. Banca incluye duración final.
- Taxi ensaya subtotal ≥70 o subtotal menos dos veces la distancia ≤−20. Omite 41. Con subtotal y distancia discretos cada grupo que contenga un positivo obliga a revisar el grupo completo si se decide igual para sus miembros. La cota es 60,36 % de ahorro. Añadir mes eleva el techo a 92,14 % si ya se sabe qué grupos contienen positivos. No permite conocerlos de antemano.

## Universal para históricos

La garantía para datos arbitrarios sin información previa requiere leer todas las etiquetas. Cambiar una sola etiqueta no leída deja intactas las observaciones del algoritmo y puede introducir un positivo. El índice evita repetir ese trabajo para un criterio fijo en una instantánea inmutable. Rehacerlo o actualizarlo ante cualquier modificación y revisar todo si la versión no coincide.

historico.csv compara seis barridos de N filas con N lecturas iniciales y seis recuperaciones de P filas positivas. Cada recuperación verifica en memoria las posiciones positivas. Se verifica además la reconstrucción exacta del vector completo fuera del coste simulado. Para taxi se reconstruyen frecuencias en orden agrupado, sin identificadores de viajes ni acceso real al detalle. Se escoge la menor representación entre posiciones uint32 y mapa de bits. Bytes sin cabeceras. El código de prueba decodifica el índice en memoria y recorre el vector local en cada ciclo. Se excluyen esos accesos, almacenamiento, construcción computacional y mantenimiento. No es una medición de latencia, energía o factura. Una caché de resultados podría ser mejor para preguntas idénticas. Cinco ciclos dejan banca en 68,23 %. Seis es el mínimo entero común bajo este modelo.

## Comparación digital

digital.csv aplica a las tres series temporales de sensores el primer estado y cada cambio de la señal binaria ya calculada. Compara con enviar posiciones positivas y verifica reconstrucción exacta sobre una rejilla de filas conocida. No reconstruye medidas analógicas ni huecos de tiempo. Ambas estrategias observan cada fila. No se ejecutó AVEVA PI ni se simularon interfaces, calidad, tiempos máximos o costes. Referencia técnica https://docs.aveva.com/bundle/pi-server-f-da-smt/page/1019169_1.html

Antes de desplegar, congelar las reglas, probar en emplazamientos y periodos nuevos contra captura completa en paralelo, incluir cambios de régimen y fallos de sensor, contrastar con un índice nativo y con PI real. Mantener intactas las alarmas y volver a lectura completa si no se puede certificar la exclusión.
