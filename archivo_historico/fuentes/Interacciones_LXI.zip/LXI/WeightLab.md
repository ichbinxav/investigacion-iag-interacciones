# WeightLab y Sensing

Partimos de la exportación F de WeightLab 12 de Qwen2.5-7B-Instruct. El paquete histórico declara 3.331.827.443 bytes con las 196 proyecciones y las dos matrices de vocabulario cuantizadas. El lector comprueba los 267 nombres, lee por demanda y verifica los bytes usados. Sin corrección opcional delta, como prescribe reader12.py. La medición adicional de LXI usa cuatro ramas con esos mismos pesos decodificados a FP32. Primero activaciones sin recuantización, luego proximidad, conservación aproximada de suma y redondeo conjunto. Grupos de 128 entradas por vector antes de cada una de las siete proyecciones por bloque. Escala y mínimo flotantes por grupo para 16 niveles, sin empaquetar ni acelerar en hardware. Se puntúan los tokens siguientes de seis secuencias ya disponibles, posiciones 11 a 16 de scores20.npz. Los 144 objetivos están correlacionados. La perplejidad es la exponencial de la media de la pérdida en logaritmo natural, con todas las salidas del vocabulario. Muestra de funcionamiento, insuficiente para concluir sobre tareas.

## Qué optimiza el redondeo

Para partes fraccionarias p ordenadas de mayor a menor, el peor valor absoluto del error sobre cualquier subconjunto es el mayor entre el total positivo y el total negativo en módulo. Se alcanza tomando todos los errores del signo correspondiente. Con r redondeos al alza conviene elegir las r mayores fracciones porque así se minimizan simultáneamente ambas sumas. Escribiendo P_r para su suma y S para la suma total, queda max(r,S)−P_r. La curva decrece hasta floor(S) y crece desde ceil(S). Entre ambos, escoger el superior si S−floor(S)>1−p_{floor(S)+1}, con índice inicial uno. La comprobación racional en rounding_check.py explora todas las 791 listas ordenadas de longitudes 1 a 7 en la rejilla 0, 1/5, …, 4/5 y todos los redondeos de cada lista.

Esta propiedad se refiere a pesos binarios de consulta, con escalas fijas. Para un contraejemplo con una proyección neuronal, tomar fracciones 0,49 y 0,48. La regla conjunta sube la primera y baja la segunda. El máximo de subconjunto pasa de 0,97 a 0,51. Sin embargo, para pesos (1,−1), el error absoluto sube de 0,01 a 0,99. El objetivo puede perjudicar incluso una única capa con pesos de ambos signos. Ver la conexión previa con Reznik en theory.md. No se reivindica como resultado nuevo.

## Resultado CPU

| Activaciones de entrada | Perplejidad ↓ | Aciertos / 144 |
|---|---:|---:|
| Referencia sin recuantizar | 43,39 | 47 |
| Cercano 4 bits | 60,19 | 41 |
| Suma 4 bits | 69,36 | 40 |
| Conjunto 4 bits | 79,14 | 40 |

El tiempo de 326,2 s incluye el recorrido conjunto desde la primera capa hasta obtener las pérdidas, con descompresión y las cuatro ramas. No es una latencia de servicio. Sin GPU ni energía medida. El resultado desaconseja activar esta regla directamente. No evaluamos una nueva exportación de pesos desde BF16, ni una comparación con las mejores cuantizaciones modernas. El acceso paralelo a los pesos BF16 fue rechazado por la revisión automática por riesgo de agotar el almacenamiento. El intento por segmentos sufrió tiempos de espera. Se usó por ello la exportación privada de siete partes ya disponible.

## Sensing

extended.csv contiene 120 señales artificiales en 256 posiciones con entre 1 y 15 cambios, cada una en cinco modalidades. De 600 ejecuciones, 40 usaron 56 medidas, 320 usaron 78 y 240 usaron 100. Media 85,33. Sin soportes incorrectos ni abstenciones observados. Se simulan las 100 respuestas y se contabiliza el prefijo requerido. No son 600 instrumentos ni 600 señales independientes. La cota heredada por señal fija anterior al sorteo de las máscaras es inferior al 0,0678 % de emitir un soporte falso bajo las hipótesis de theory.md. No garantiza hallar siempre una solución, amplitud exacta ni ausencia de daño físico. Los límites de soporte y de ruido impiden trasladar este certificado directamente a textos.
