# Interacciones II · 21 de diciembre de 2026

El archivo Interacciones_II.html reúne los resultados y funciona sin conexión. Demostracion.md contiene los argumentos matemáticos, los ejemplos extremos y las condiciones bajo las que se aplican. El trabajo es exploratorio. Los resultados no acreditan prioridad científica.

## Recalcular los números publicados

Desde la carpeta descomprimida, la primera secuencia requiere solo Python y NumPy. Los 38 fragmentos de medidas en temporal permiten reconstruir las pérdidas de todo el vocabulario, los errores de salida, los aciertos y los intervalos sin ejecutar Qwen.

~~~sh
python3 resumen.py
python3 validar.py
python3 teorema.py
python3 informe.py
~~~

El último comando regenera el informe a partir de las tablas de entrada incluidas, el estilo, el guion interactivo y el texto de la plantilla. Los valores narrados en texto corresponden a la ejecución del 21 de diciembre. Si se cambian las hipótesis o los datos habrá que revisar ese texto.

Para repetir también las simulaciones, los entrenamientos pequeños y el estudio olfativo, se pueden instalar las versiones de requirements.txt y ejecutar lo siguiente.

~~~sh
python3 cuantica.py
python3 cotas.py
python3 limites.py
python3 digitos.py
python3 olfato.py
python3 resumen.py
python3 validar.py
python3 informe.py
~~~

El programa olfato.py sin argumentos reproduce la comparación entre repeticiones y el diseño de 64 condiciones. La partición en grupos de participantes necesita el fichero individual original, que no se incluye. Se comprueba su identidad antes de leerlo. Para repetir esa parte basta uno de los dos modos siguientes.

~~~sh
python3 olfato.py --descargar
python3 olfato.py /ruta/data_in_brief_V2.xlsx
~~~

Las 400 particiones son análisis de sensibilidad sobre el mismo estudio. El ajuste base para cada pareja emplea los promedios de los componentes aislados del grupo de destino. El término adicional requiere una evaluación previa de la misma pareja. Cada grupo ajusta sus propios coeficientes sin ninguna pareja que comparta ingredientes con la pareja objetivo. En la tabla repeticiones_ma.csv, la primera y segunda repetición se determinan por la marca Repeat. En la tabla particiones_ma.csv los casos repetidos se promedian primero por ensayo y luego por pareja.

## Volver a ejecutar la capa de salida de Qwen

Los programas de cálculo matricial de esta versión están escritos para Linux x86-64, CPU con AVX512-BF16, g++ con OpenMP, NumPy y SciPy. Solo se necesita esta configuración para recomputar las proyecciones. Los resúmenes numéricos funcionan con NumPy en equipos normales. Se usaron Python 3.12 y g++ 14.2.0. El orden de las operaciones puede introducir pequeñas diferencias en otras máquinas.

Las entradas congeladas están en datos/estados.npz para Paths y el cuerpo BF16, en ese orden, y datos/tc4.npz para el cuerpo TC4. Contienen los 984 vectores finales de dimensión 3584 en BF16, almacenados como palabras uint16 después de la normalización. Los obtenidos a partir de WeightLab 19 se conservaron al ejecutar este estudio. En datos/scores19.npz figuran los identificadores de tokens y las pérdidas de control del ensayo previo. La cabecera b4 contiene el esquema de tensores del cuarto archivo y el inicio de ese fragmento. Se añadió la licencia original del modelo.

Para recalcular las salidas desde los pesos se requiere el [cuarto archivo original de Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/blob/main/model-00004-of-00004.safetensors), o los 19 archivos H0 a H18 de la ejecución anterior. Los pesos completos de Qwen y el modelo comprimido de varios GB no se incluyen en el paquete. El preparador extrae un banco de 1.089.994.752 bytes.

Los programas reanudan un trabajo si ya encuentran un fragmento. Para forzar un cálculo nuevo, se debe conservar aparte la carpeta de medidas originales, por ejemplo, en una copia recién descomprimida.

~~~sh
mv temporal medidas_originales
bash compilar.sh
python3 preparar.py /ruta/model-00004-of-00004.safetensors banco
python3 qwen.py banco
python3 transferir.py banco
python3 resumen.py
python3 validar.py
python3 informe.py
~~~

Si ya se dispone de H0 a H18, puede omitirse preparar.py y pasarse el directorio correspondiente a qwen.py y transferir.py. Las fuentes y antecedentes de los estados completos de los 28 bloques están documentados en los ficheros de referencia de WeightLab 19 en datos. Para la reconstrucción desde los 28 bloques originales se requiere el paquete de WeightLab 19. Los comandos aquí indicados parten de los estados finales archivados.

### Cómo interpretar Qwen

- El estudio cambia la precisión de la proyección final de 152.064 por 3.584 pesos. La entrada de la proyección es fija para cada cuerpo. Se comparan la red Paths de WeightLab 19, su control TC4 y la referencia BF16.
- Los primeros nueve fragmentos de 24 tokens se usan para seleccionar las máscaras. Siguen dos de desarrollo, seis históricos y veinticuatro adicionales. Del último conjunto se descartan las ventanas de índice 18 y 34, con numeración desde cero sobre las 41, por solapamiento de ocho tokens. Los grupos se eligen una única vez sobre Paths y se aplican sin reajuste en las demás condiciones.
- temporal/res0.npz a res18.npz contienen la normalización logarítmica parcial, las puntuaciones de los tokens correctos, los máximos, errores acumulados y las máscaras. El orden de las máscaras es azar, peso, individual, conjunta y regularizada. Cada fila usa cuatro bytes little-endian para sus 28 indicadores. La regla regularizada es la mezcla de criterios 80/20. Su serialización contiene la máscara, los diez grupos de 4 bits y los dieciocho de 3 bits, cada bloque en orden creciente de columna. Cada grupo comienza con la escala FP16. Las huellas de fragmentos.csv corresponden a este flujo regularizado. Solo se conservaron las máscaras y las medidas.
- En resultados/perdidas_qwen.npz el índice de condiciones sigue tags. La última entrada tc4_total se recupera directamente de las pérdidas históricas para la comparación global. Los arrays top1 y logits_correctos corresponden a las primeras nueve condiciones recalculadas. temporal/control0.npz a control18.npz guardan la segunda pasada. La variable cuerpo en resultados/validacion.csv selecciona la parte previa a la salida. La regla original conserva la salida BF16 en ese mismo cuerpo. Solo el cuerpo BF16 con salida original coincide con el modelo entero BF16.
- Los errores de la evaluación principal se calculan con la salida real BF16 multiplicada con acumulación FP32. La perplejidad es la exponencial de la media de la pérdida logarítmica. Cada fragmento aporta 24 posiciones. La columna ppl085 muestra el resultado con el factor común de 0,85 de la investigación anterior. Los intervalos emparejan 10.000 remuestreos de fragmentos y no incluyen variabilidad de entrenamiento. Los seis experimentos de transferencia comparten el mismo corpus. En resultados/ventanas.csv los números son índices originales de las ventanas desde cero. El informe muestra el orden dentro de cada muestra desde uno.
- Con Paths se calcula el tamaño del cuerpo restando 281.014.272 bytes al archivo verificado de WeightLab 19. La máscara y las escalas se incluyen al estimar el tamaño de la sustitución. Es una proyección contable sobre su cabecera y formato. El nuevo archivo completo no se construyó ni se midió en dispositivos.

## Mapa de los demás resultados

- seis.csv identifica cada selección por una máscara donde el bit menos significativo representa el interruptor 1. familia.csv recoge las comprobaciones para los borrados de orden 1 a 4. incertidumbre.csv contiene las fracciones exactas para los ejemplos extremos de 3 a 100 borrados. diametros.csv da el límite por programación lineal para 3 a 16 variables, incluido el caso de pocas variables conservadas.
- cuantica.csv contiene simulaciones por semilla y profundidad. La columna pares se refiere a conservar únicamente términos de orden uno o dos en la expansión de Pauli para elegir. Es diferente de la regla de los 36 borrados de certificados.csv. La máscara de selección utiliza el bit 0 para el primer cúbit. limites.csv restringe el intervalo mediante todas las mediciones, con y sin perfil por orden. Las pequeñas desviaciones de cero en torno a 10⁻¹⁵ proceden de la aritmética de coma flotante.
- pred_digitos.npz contiene las puntuaciones de las ocho redes, las dos cantidades de calibración y las siete referencias. Los archivos digitos_*.bin son redes realmente codificadas de la primera semilla con 216 imágenes de calibración. La función unpack en digitos.py las decodifica. Las escalas, sesgos, máscaras y cabecera entran en el recuento. El criterio conjunto se optimiza exactamente por neurona sobre las activaciones originales de cada capa. Las salidas se evalúan propagando por la red comprimida.
- diseno_olfato.csv contiene un diseño sin observaciones nuevas. Los signos de su última columna definen el contraste en la escala que se fije antes de medir. Los 64 renglones incluyen condiciones compartidas. Las intensidades de los componentes aislados no se sustituyen por intensidades en el interior de la mezcla.

## Atribución y lectura

El HTML incluye la bibliografía matemática y experimental. Los datos de Ma, Tang, Xu y Thomas-Danguin de 2021 proceden de [la versión 2](https://doi.org/10.15454/51OVY6) y del [libro conservado por Pyrfume](https://github.com/pyrfume/pyrfume-data/tree/main/ma_2021) con objeto Git dc19c60a475a5ab703bb52c7d72853245226dd6a. El CSV conserva las siete columnas relevantes de la segunda hoja. Se ha respetado la exclusión del participante 47 de la tabla de registros individuales. Los dígitos provienen de scikit-learn y UCI. La referencia de lenguaje es [Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct), con ventanas cortas de [WikiText](https://huggingface.co/datasets/Salesforce/wikitext) procedentes del ensayo anterior. Se incluye la licencia Apache del modelo. La implementación del cuantizador parte del código de WeightLab 19 inspirado en [QTIP](https://arxiv.org/abs/2406.11235).

La tabla SHA256SUMS permite comprobar la integridad del contenido original antes de volver a ejecutar los programas.
