# Interacciones XLIX · ¿Cuánto hay que medir para detectar cambios?

| Hallazgo | Evidencia y límite |
|---|---|
| 23 lecturas, mínimo exacto para 256 posiciones, 15 cambios y 4 fallos | Pesos finos, referencia y ruido de fondo nulo. Con ruido diferencial ≤1 se exige una rejilla de paso >560 para aplicar la garantía discreta C23 |
| 56 lecturas, siete niveles, 15 cambios, 4 fallos | Q56, paso de los cambios >12 con ruido diferencial ≤1. Es una cota superior y no el mínimo demostrado |
| 32 lecturas aleatorias | Riesgo de omisión ≤1,69 × 10⁻¹⁴ para un cambio fijo con alguna amplitud >24, siete niveles y cuatro fallos. Las máscaras deben ser independientes del cambio |
| Superioridad industrial universal o tres invenciones propias | Sin evidencia suficiente |

## Decisión

El resultado más útil es poder escoger una garantía según el instrumento. Con una señal continua y amplitud desconocida, 56 lecturas no sustituyen la garantía de XLVIII. XLVIII toleraba hasta siete cambios de norma suficiente con cuatro fallos bajo un modelo distinto. Las cifras de reducción son de valores agregados frente a lecturas individuales si cada suma se obtiene directamente. Si primero se digitalizan las 256 posiciones no se ahorra adquisición física.

## 1–4. Mínimo, construcciones, ruido y abstención

La prueba completa está en Teoria.md. Una lectura defectuosa se cuenta por fila afectada en la unión de ambas fechas. Las 256 posiciones y las amplitudes se expresan en unidades del banco. No hay saturación, los pesos son exactos y la referencia utiliza las mismas máscaras. Cada lectura tiene error analógico ≤0,25 y redondeo de paso 0,5. El error diferencial queda acotado por 1. Los escenarios reales deberán verificar estas hipótesis de modo independiente.

| Diseño fijo | Lecturas | Niveles disponibles | Cambios protegidos | Fallos | Paso suficiente |
|---|---:|---:|---:|---:|---:|
| C23 | 23 | 281 | 15 | 4 | >560 |
| Q26 | 26 | 7 | 5 | 4 | >12 |
| Q56 | 56 | 7 | 15 | 4 | >12 |
| B58 | 58 | 2 | 9 | 4 | >2 |
| B86 | 86 | 2 | 15 | 4 | >2 |
| B57ideal | 57 | 2 | 15 | 0 | >2 |

El paso es una rejilla común. Por ejemplo, +16, −32 y +48 encajan en el paso 16. Cambios arbitrarios de amplitud superior a 16 no cumplen necesariamente el modelo. Si el vector se desvía de la rejilla, Q56 con paso 16 admite una suma de errores absolutos inferior a 2/3. Para señales continuas el certificado conservador por determinantes se vuelve demasiado débil. A 15 cambios, cuatro fallos y siete niveles, la distancia al mínimo sigue abierta. La cota 23 aplica a garantía continua uniforme o a rejillas racionales sin tope de amplitud, bajo el modelo de la prueba.

**Sin conocer el número de cambios.** Con alguna amplitud ≥32 y siete niveles, 21 lecturas permiten acotar el riesgo de omisión por debajo de una millonésima. Con amplitud ≥16 y cuatro niveles bastan 27 para esa cota. Para 32 lecturas a siete niveles se probaron 10.000 casos con amplitud 32, sin omisiones en el ensayo de margen. Esto no verifica empíricamente probabilidades tan pequeñas. La cota proviene de la prueba. Si las máscaras se conocen antes de construir el cambio, counterexample.npz exhibe una diferencia invisible. Si no se acredita la independencia ni una hipótesis determinista suficiente, hay que abstenerse. Para 4.096 bloques el cálculo incluye la unión de riesgos. Con siete niveles y amplitud 32, 27 lecturas por bloque dejan el riesgo global acotado por 2,49 × 10⁻⁷.

**Prueba de estrés.** 23 diseños por 72 escenarios por 640 entradas. Son 1.059.840 evaluaciones y 46.080 entradas compartidas, no un millón de sistemas independientes. Las 176.640 evaluaciones sin cambio no produjeron alarmas. Se detectaron 817.773 de 883.200 evaluaciones con cambios. Las 30.720 evaluaciones que el script clasificó dentro del certificado discreto pasaron, incluidas 5.120 de Q56. No se seleccionaron por el resultado observado. Se anulan las f diferencias más fuertes, que es el peor caso para la regla de recuento bajo la alternativa. La prueba no simula todas las averías materiales posibles.

Se incluyen Walsh parcial, marco equiangular de XLVIII, seno y coseno desplazados, máscaras aleatorias densas y dispersas, incidencia regular, particiones, códigos binarios y de siete niveles, Cauchy y mezclas. La incidencia regular es una candidata de tipo expansor sin prueba de expansión. RS32 y RS64 son realizaciones Cauchy relacionadas con códigos MDS, sin ejecución de un decodificador Reed–Solomon. El control de XLVIII en stress.csv usa máscaras binarias directas y un detector común, no sus nueve repeticiones del total. Los diseños tienen capacidades distintas y los totales no constituyen una clasificación de superioridad.

## 5. Escala

schedule.cpp tomó 431,2 ms para 524.288 asignaciones entre 1.048.576 posiciones sintéticas, con 26.340 KiB de RSS máxima en una pasada CPU. El óptimo se demuestra solo para varianzas independientes y lecturas de igual coste. La prueba no incluye adquisición, redes, energía ni latencia de hardware.

## 6–7. Competencia

Se ensayaron OMP, Lasso, IHT y HTP con cuatro matrices firmadas normalizadas, 64 mediciones, ruido gaussiano de desviación 0,01 y soportes de 4, 8 o 15. Los algoritmos salvo Lasso reciben el tamaño real del soporte. Se puntúan los k mayores coeficientes para todos. Lasso recuperó el soporte en el 91,33 % con el híbrido, 92,33 % con la aleatoria y 94,67 % con incidencia regular. La aleatoria y Lasso lograron menor error relativo medio, 0,1072 frente a 0,1281 del híbrido. La garantía de Q56 no se transfiere a esta normalización. El Hadamard truncado consecutivo tiene columnas repetidas y falló en todos los ensayos de soporte. No generalizar a otros órdenes.

Sobre las mismas 13 escenas [ABU](https://github.com/sxt1996/Airport-Beach-Urban-ABU) y mismas bandas impares, se repitió XLVIII con contraste y se añadió el autoencoder de PyOD con diez épocas por escena. AP media 0,5066 frente a 0,2930 y 0,3573 con contraste tras el autoencoder. Ganamos en 11 de 13 escenas frente a la variante directa. El control sencillo Ledoit-Wolf con contraste de XLVIII ya daba 0,4950 y un acierto más en las alertas del 1 %. Son datos conocidos y el ajuste es transductivo por escena. No demuestra liderazgo frente a redes hiperespectrales especializadas. Como referencia descriptiva, nuestra AUC urbana media es 0,9865. HUE-AD en la tabla 7 de la referencia de Revision.md ronda 0,987, con protocolo distinto. La distancia al mejor método actual queda sin certificar.

## 8–9. Motor y señales físicas nuevas

controller.py reúne planes de core.py y risk.py. El catálogo filtra niveles, suma, ruido, fallos y presupuesto, y ordena por riesgo y coste. Los campos de coste y ms son parámetros del usuario por operación. El controlador no calibra hardware por sí solo ni valida los supuestos de entrada. Una petición sin plan admisible devuelve abstención. La regla de alarma debe ejecutarse aunque la ausencia de cambios no pueda certificarse.

| Archivo real con submuestreo retrospectivo | Uniforme | QR | Varianza | Reducción de traza |
|---|---:|---:|---:|---:|
| UCI Gas, 32 de 128 características | 0,3732 | **0,1682** | 0,1895 | 0,1790 |
| ECG, 64 de 256 valores | **0,0545** | 0,0586 | 0,0556 | 0,0612 |

RMSE estandarizado por variable con estadísticas del entrenamiento y el mismo reconstructor lineal. [Gas](https://archive.ics.uci.edu/dataset/224/gas+sensor+array+drift+dataset) usa lotes 1–6 para ajustar y 7–10 para evaluar, 7.977 registros de prueba. Son características derivadas, no 128 sensores independientes. [ECG](https://docs.scipy.org/doc/scipy/reference/generated/scipy.datasets.electrocardiogram.html) usa 250 ventanas y después 171 sin solapamiento de una única señal. Es una prueba matemática sin uso clínico. En ambos casos gana un control. No validan Q56 en un instrumento.

## 10. Originalidad y reproducción

Véanse Revision.md para antecedentes y Teoria.md para demostraciones. No se han acreditado patentes, revisiones externas ni ahorro económico. En una copia limpia de XLIX, con Python 3.12, g++ y dependencias de requirements.txt, ejecutar bash repeat.sh. El script descarga los datos y verifica hashes. El ZIP consolida el código previo disponible de XLVI a XLVIII con sus antecedentes. No se volvieron a ejecutar todos los estudios históricos.

stress.csv contiene agregados. En samples.npz la fila j de critical guarda para cada entrada el residuo ordenado en posición 2f+1 de mayor a menor antes del borrado. Superar 1 indica detección. La entrada correspondiente se obtiene de diff[j//23]. designs.npz guarda matrices. verify.py valida el recuento, pruebas de rango y el contraejemplo. cs.csv y physical.csv tienen resultados individuales. Los tiempos de grupos se repiten en las filas individuales y no deben sumarse. risk.csv y blind.csv son simulaciones auxiliares con semillas. Los descendientes científicos de los algoritmos comparados no son invenciones propias.
