# Interacciones XXIV | Cuándo se puede dejar de medir

Nota matemática y experimental. Se desea identificar el conjunto exacto de positivos y verificar directamente cada positivo. Una consulta devuelve sin error una etiqueta binaria. El orden, de mayor a menor riesgo, se obtiene antes de las verificaciones y los empates se resuelven sin usar la etiqueta. Se supone coste unitario. El código guarda la lista de menor a mayor y la recorre al revés.

## 1. Mínimo exacto por lista

Para un positivo llamamos desplazamiento al número de negativos que lo preceden. Hay n posiciones, p positivos y un límite k ≥ 0 al desplazamiento. No se conoce p. Se consulta hasta el negativo número k+1 o el final. El coste exacto es min(n,p+k+1).

La suficiencia se sigue de que ningún positivo puede venir después de k+1 negativos. Los primeros k+1 negativos o todos si hay menos son indispensables. Convertir uno solo en positivo le deja a lo sumo k negativos delante y no aumenta el desplazamiento de ningún otro. Además hay que verificar los p positivos. La estrategia alcanza la cota sin conocer las etiquetas. Este mínimo es condicional a la información admitida. Un sensor complementario puede cambiarlo.

Si se permiten hasta e positivos en posiciones arbitrarias más allá de la regla, sea h el número real de esas infracciones. Con h menor que e, todo negativo es obligatorio porque cualquiera podría ser una excepción adicional. Con h=e, el certificado más pequeño vuelve a tener min(n,p+k+1) lecturas. Una vez confirmados todos los positivos y los primeros k+1 negativos, cada una de las e excepciones mantiene delante de ella esos negativos verificados. No puede haber otra. Encontrar las excepciones sí puede costar más que certificar una lista conocida.

## 2. Perfiles de restricciones y lotes compartidos

En una lista, impónganse varios límites h(k) ≤ e(k) a la vez. Sea k* el menor k cuyo límite se cumple con igualdad. Si no hay igualdad se necesita toda la lista. Si la hay el mínimo de certificación es min(n,p+k*+1). Para la suficiencia se usa la restricción en k*. El cambio aislado de cualquiera de los primeros k*+1 negativos respeta los límites con holgura y también todos los saturados. Para una lectura secuencial, se puede parar al haber visto k+1 negativos y e(k) infracciones para algún k. Antes de eso, o queda algún positivo o el siguiente negativo admite un cambio aislado a positivo.

**Proposición sobre grupos solapados.** Cada lote i tiene su propio orden y un umbral k_i. Para cualquier colección de grupos G imponemos que la suma de infracciones h_i de sus lotes sea como máximo e_G. Un lote está cubierto si pertenece a algún grupo cuya suma ya alcanza su tope real. El certificado mínimo total es la suma de min(n_i,p_i+k_i+1) en lotes cubiertos y n_i en los demás.

**Prueba.** En cualquier lote, transformar uno de sus primeros k_i+1 negativos en positivo no aumenta ninguna suma. En un lote sin cobertura puede transformarse incluso un negativo posterior. Cada suma que lo incluye sube a lo sumo una unidad y tenía holgura entera. Esas consultas y todos los positivos son forzosos. A la inversa, con ellas confirmadas, cada infracción original sigue teniendo por delante los k_i+1 primeros negativos de su lote. Un positivo adicional en una posición sin consultar aumentaría una suma ya saturada. No queda ninguna alternativa. Esta prueba admite grupos solapados de lotes disjuntos, con un orden por lote.

En tres lotes A, B y C, si A+B y B+C permiten una excepción cada uno, una excepción confirmada en B puede cerrar las dos posibilidades. El caso solo es válido si esos límites están justificados. En redes.py se probaron 431.731 combinaciones admisibles de etiquetas y restricciones para tres lotes pequeños, examinando todos los subconjuntos que incluyen los positivos. verificar.py contrastó además 18.623 casos de hasta ocho posiciones, con perfiles e inversiones totales.

## 3. Otra medida del error de orden

Sea d la suma de desplazamientos, el número total de pares invertidos negativo antes de positivo en orden de revisión. Admitimos d ≤ b. Si en un prefijo se han visto z negativos y d₀ inversiones, cualquier positivo pendiente costaría al menos z inversiones nuevas. Se puede parar si d₀+z > b. Cuando el resto es todo negativo y la desigualdad no se cumple aún, cambiar el primer punto pendiente a positivo demuestra la necesidad de continuar en una lectura por prefijos.

Para un certificado de la tabla conocida, un negativo en posición j, comenzando en uno, cambia d en j−1−p si se vuelve positivo. Al convertir simultáneamente m negativos en positivos hay que restar a la suma de cambios individuales m(m−1)/2. Los negativos con cambio individual ≤ b−d son forzosos. Entre los restantes, los cambios individuales son enteros distintos y al menos b−d+1. Por tanto el cambio conjunto es como mínimo m(b−d+1), mayor que la holgura para todo m positivo. Sumando las verificaciones de positivos se obtiene el mínimo exacto. estudio.py contrasta esta variante y separa mínimo conocido de coste de búsqueda. El modo retrospectivo lee el presupuesto verdadero para cuantificar una referencia inalcanzable de antemano.

## 4. Qué cuesta ignorar dónde se esconde el fallo

Tras un prefijo, queden N posiciones simétricas donde pueden ocultarse hasta r positivos arbitrarios, con r entre 1 y N. Con m consultas individuales y obligación de confirmar todos, la mejor probabilidad uniforme en el peor caso es C(m,r)/C(N,r). Una muestra uniforme lo alcanza. Para la cota superior, colocar exactamente r positivos al azar hace simétricos los índices restantes incluso con consultas adaptativas. La probabilidad media de obtenerlos todos coincide con ese cociente, luego alguna disposición no lo supera. A certeza se exige m=N. En cambio para detectar al menos uno cuando hay exactamente r, basta exigir 1−C(N−m,r)/C(N,r) mayor o igual al objetivo. azar.csv da valores exactos. Con 10.000 posiciones y cinco positivos, al 95 % se necesitan 9.898 para todos frente a 4.507 para uno.

## 5. Datos y limitaciones

Se reutilizan observaciones de XV–XVII. Distribución UCI bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Hébrail y Bérard, electricidad](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption), [Steel Plates Faults](https://archive.ics.uci.edu/dataset/198/steel+plates+faults) y [McCann y Johnston, SECOM](https://archive.ics.uci.edu/dataset/179/secom). electricidad.npz contiene 2.049.280 minutos completos. El indicador usa tensión por intensidad dividido por 10 y redondeado. La referencia es potencia activa de al menos 8 kW. Se descartan minutos incompletos. Es una reconstrucción retrospectiva que supone que ambas magnitudes auxiliares ya están disponibles. Los dos tipos de acero comparten piezas. Se clasifican tipos de defectos entre piezas defectuosas. SECOM registra fallos de fabricación. Para acero y semiconductores se entrena ExtraTrees con el 40 % inicial tras permutar por semilla 24. Se eliminan del predictor las columnas de etiquetas. La imputación se ajusta solo en entrenamiento.

19 lotes de calibración por tarea. Se aprende k como máximo de los desplazamientos por lote, con cero para lotes sin positivos. Para un lote futuro intercambiable, la probabilidad marginal de superar el máximo es como mucho 1/20 por simetría. No se garantiza el conjunto de todos los lotes ni la estabilidad temporal. Los costes de calibración son 77.824 lecturas en electricidad y 608 por tarea industrial. Los restos de lote, los datos de entrenamiento y las particiones se detallan en diseno.csv. La tabla usa únicamente pruebas.

| Tarea | Prueba | Positivos | k | Consultas | Perdidos | Consultas con k+1 | Perdidos |
|---|---:|---:|---:|---:|---:|---:|---:|
| Electricidad | 1.970.176 | 356 | 0 | 836 | 1 | 1.318 | 0 |
| Manchas | 544 | 23 | 1 | 57 | 0 | 74 | 0 |
| Suciedad | 544 | 19 | 13 | 257 | 0 | 274 | 0 |
| SECOM | 320 | 16 | 26 | 286 | 0 | 296 | 0 |

Al autorizar además una infracción arbitraria por lote eléctrico se necesitaron 1.966.082 consultas. Si se supone una única infracción compartida entre los 481 lotes, la búsqueda por indicador global la encontró en la primera lectura adicional, total 837. Ese límite se planteó tras el ensayo. Con permiso para dos, la misma muestra exige las 1.970.176 consultas. El ejemplo ilustra la dependencia de la hipótesis.

En orden temporal, el método calibrado omitió 10 de 334 picos. Añadir uno al margen los recuperó. En 21 particiones aleatorias de los mismos datos, el margen ampliado falló en la semilla 44 con dos omisiones. Los ensayos se solapan. Como control, una regla de indicador ≥795 escogida retrospectivamente dio 415 consultas y cero omisiones en la prueba principal. El umbral obtenido como mínimo positivo de calibración perdió 52. Los resultados no acreditan ahorro económico, energía ni superioridad universal.

## Fuentes de comparación y reproducción

[Disser y Kratsch, búsqueda robusta](https://arxiv.org/abs/1702.05932), [Callaghan y Müller-Hansen, parada estadística](https://doi.org/10.1186/s13643-020-01521-4) y [Lewis, Yang y Frieder, revisión certificada](https://arxiv.org/abs/2108.12746) son precedentes relacionados. La fórmula con grupos solapados es una candidata para revisión especializada. La búsqueda temática no demuestra prioridad.

Ejecutar en orden estudio.py, excepciones.py, contraste.py, referencia.py, verificar.py y redes.py. El archivo lotes.npz conserva los lotes ordenados y sus etiquetas para XXV. La validación no es externa.
