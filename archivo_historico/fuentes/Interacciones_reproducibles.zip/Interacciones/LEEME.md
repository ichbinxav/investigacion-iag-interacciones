# Matemáticas de las interacciones

Análisis del 21 de diciembre de 2026. Estos archivos permiten repetir los cálculos del informe interactivo. Las comparaciones científicas son exploratorias. Se probaron varias formulaciones en los mismos datos, sin reservar un estudio independiente para elegir al ganador.

## Reproducción local

El análisis principal solo requiere Python y NumPy. Los dos primeros programas trabajan sin internet y generan las tablas del directorio resultados. La prueba adicional de sensibilidad a las personas del panel utiliza el libro original, pandas y openpyxl. El libro no se distribuye con este paquete. Se puede pasar su ruta local o ejecutar la descarga opcional desde el repositorio público de Pyrfume.

```sh
python3 analisis.py
python3 redes.py
python3 panel.py --descargar
```

Para utilizar un libro ya descargado, el tercer comando sería `python3 panel.py /ruta/data_in_brief_V2.xlsx`. El programa comprueba que el contenido coincida con el original analizado antes de leerlo. Los resultados de la prueba de sensibilidad ya están incluidos. Se usaron Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 y openpyxl 3.1.5, con la semilla 20261221. Puede haber pequeñas diferencias numéricas según la biblioteca de álgebra lineal. Con varios hilos, fijar OPENBLAS_NUM_THREADS=1 puede reducir el tiempo de ejecución.

## Datos y atribución

- Ma, Y., Tang, K., Xu, Y. y Thomas-Danguin, T. (2021). [Datos v2](https://doi.org/10.15454/51OVY6) y [protocolo](https://doi.org/10.1016/j.dib.2021.107143). Se usó el [libro original en Pyrfume](https://github.com/pyrfume/pyrfume-data/blob/main/ma_2021/data_in_brief_V2.xlsx), objeto Git dc19c60a475a5ab703bb52c7d72853245226dd6a. En datos/ma_medias.csv se seleccionaron Trial, Repeat, odor A, odor B, IA, IB e IAB de la segunda hoja, tras quitar espacios en los títulos. Se guardaron 14 cifras significativas. Los datos del panel individual se usaron solo para la comprobación suplementaria. El protocolo excluyó a la persona 47. Los 222 ensayos corresponden a 198 parejas distintas. El número de participantes por ensayo fue de 30 antes de la exclusión. Las intensidades de los componentes dentro de la mezcla no se usan como predictores.
- Szulczyński, B. y Gębicki, J. (2019). [Sensors 19, 3473](https://doi.org/10.3390/s19163473), tabla 6. datos/sensores_t6.csv contiene las dos mitades de la tabla en formato de pares. En orden de 0 a 7 figuran hexano, ciclohexano, tolueno, o-xileno, trimetilamina, trietilamina, α-pineno y β-pineno. c1 y c2 son los cosenos a los dos niveles de intensidad del artículo.
- Yan, L., Liu, J. y Fang, D. (2015). [Sensors 15, 5697](https://doi.org/10.3390/s150305697), tabla 2. datos/yan_t2.csv conserva los valores numéricos publicados. Los códigos de grupos indican las fórmulas originales. Hay tres condiciones por grupo. Las entradas son 1,07 por el logaritmo natural de la actividad odorante, según la aproximación de los autores. MVM y SCM son las predicciones redondeadas del artículo. El experimento evalúa transferencia entre protocolos, no rendimiento en una escala común.
- La identidad sobre subconjuntos observados se deduce de [Galicza y Pete, ecuación 2.5](https://arxiv.org/abs/2010.10483) y la descomposición funcional [ANOVA de Owen](https://artowen.su.domains/mc/A-anova.pdf). El modelo vectorial y la advertencia sobre las salidas imaginarias aparecen en [Pellegrino y cols., 2025, ecuación 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC12363845/). El trabajo presentado aquí no reivindica novedad matemática.

## Archivos de resultados

- resumen.json reúne errores por modelo, parámetros de ajuste global, controles de escala y resultados de las pruebas por enumeración. Las entradas de los ajustes se mantienen en la escala original de cada experimento.
- predicciones_ma.csv registra una fila por pareja sin considerar el orden. Las repeticiones se promedian primero. Cada ajuste de validación excluye todas las parejas que contienen un ingrediente de la pareja objetivo. Las entradas IA e IB son medidas en otras muestras del mismo ensayo y las personas que las evalúan pueden coincidir con las que evalúan IAB. Cada modelo calibrado se ajusta minimizando la suma de errores cuadrados. Las rectas incluyen intercepto. La fórmula normalizada usa un parámetro no negativo, VEC ajusta un único coseno y norma_p ajusta el exponente de una norma de potencia. Se incluye una suma sin truncamiento solo como diagnóstico.
- conjuntos_ma.csv, conjuntos_c1.csv y conjuntos_c2.csv contienen todas las agrupaciones completas de tres ingredientes en adelante, su autovalor mínimo y el valor de la forma cuadrática sobre el vector de unos. Los grupos de cada estudio se solapan. El criterio de incompatibilidad es un autovalor menor que −10⁻¹⁰.
- transferencia.csv registra las predicciones por condición de Yan. El valor nan significa que la raíz cuadrada del modelo no es real. La clave n de las métricas indica el número de casos válidos. No se deben comparar errores de distinto número de casos como si cubrieran el mismo conjunto.
- panel.json y remuestreo.csv contienen el resumen y los recuentos de 2.000 remuestreos por persona. La clave separacion_por_personas añade las medianas y percentiles 2,5 y 97,5 de 400 particiones disjuntas de los participantes entre los dos tipos de evaluación. En cada lista de tres cifras el orden es percentil 2,5, mediana, percentil 97,5. Las diferencias se calculan antes de obtener los percentiles, emparejando cada partición.
- conservacion.csv contrasta la fórmula espectral con la enumeración de todas las entradas y máscaras en cinco tareas binarias.
- redes.csv y redes.json contienen los resultados de dos redes abstractas en cada una de las 256 selecciones posibles y por presupuesto fijo. La puntuación se define como uno menos el error cuadrático del predictor condicional dividido por la varianza del objetivo. Para cada enlace se multiplica el signo de sus extremos. Cada enlace conservado aporta un octavo de la varianza total.

