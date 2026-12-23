# Entrenamiento de modelos: qué información basta

## Respuesta
- **Evaluaciones: sí hay certificado exacto y ahorro, pero solo para descartar candidatos.** Si el líder falla W ejemplos del banco, un candidato queda descartado en cuanto falla W. No hacen falta más resultados y con menos no se puede. MEDIDO con 30 clasificadores pequeños en dígitos: 83 % menos evaluaciones que evaluarlo todo y 53 % menos que el mejor rival exacto, con 0 decisiones distintas en 870.
- **El criterio previo no se cumplió entero:** pedía ganar en dos escenarios. En los puntos de control de una red que va mejorando, el ahorro es del 1,6 %.
- **Ejecuciones: sin hipótesis sobre las curvas no existe certificado para pararlas antes.** Solo cabe un riesgo estadístico. Ahí nuestra regla **pierde** frente a la reducción sucesiva, que es pública: 69,4 % de las épocas frente al 64,6 %.
- **Datos: hay certificado en modelos convexos (SVM), pero se obtiene después de entrenar y ya es conocido.** Para redes profundas no doy ninguno.
- **Producto:** un complemento de evaluación para equipos que comparan muchos candidatos. No es un «entrenamiento a mitad de precio». El ahorro sobre la factura total y en energía está **sin demostrar**.

## Qué se necesita y qué se usa
| Parte | Decisión real | Se usa hoy | Mínimo que basta | Certificado |
|---|---|---|---|---|
| Evaluar | ¿Supera el candidato al líder? | Todo el banco | W fallos para descartar; N−W+1 aciertos para aceptar | Exacto: basta, y con menos no se puede |
| Ejecutar | ¿Qué configuración uso? | Todas hasta el final, o reducción sucesiva | Sin hipótesis, todas las épocas | Solo con riesgo, para tareas parecidas |
| Datos | ¿Qué ejemplos cambian el modelo? | Todos, sin duplicados | En SVM, los vectores soporte | Exacto, a posteriori |

## 1. Evaluaciones
### Teorema (DEMOSTRADO)
**Hipótesis.** Banco fijo de N ejemplos; cada resultado es acierto o fallo y no cambia al repetirlo. El líder acierta R y falla W = N−R; ambos números se conocen. El candidato solo gana si acierta **más** que R. No se supone nada sobre los ejemplos sin ver.

1. *Basta para descartar.* Con W fallos vistos, el candidato acierta como mucho N−W = R. No gana.
2. *Con menos no se puede.* Con f < W fallos vistos, los ejemplos sin ver podrían ser todos aciertos. Tendría N−f > R y ganaría. Así que ningún conjunto de resultados con menos de W fallos certifica el descarte, y todo certificado tiene al menos W ejemplos.
3. *Para aceptar* hacen falta y bastan R+1 aciertos vistos. Con a ≤ R aciertos, el resto podrían ser fallos y no ganaría.
4. *Con margen.* Si solo interesa un candidato que gane por al menos m ejemplos, basta con W−m+1 fallos (misma demostración, con R+m en lugar de R+1).

El certificado mínimo es W/N del banco para descartar y (R+1)/N para aceptar. Un líder con el 97 % de aciertos permite descartar con el 3 %; uno con el 50 % exige al menos la mitad.

**Mínimo del certificado no es mínimo del método.** W es lo que gastaría quien ya supiera dónde falla el candidato. Un método real tiene que buscar esos fallos, y en el peor caso lee los N ejemplos.

**Coste medio (DEMOSTRADO).** Sean G los fallos del líder que el candidato acierta y L los aciertos del líder que el candidato falla, con L ≥ G.
- *Al azar:* W(N+1)/(W−G+L+1), que es la posición media del fallo número W entre los W−G+L que hay.
- *Primero donde falló el líder y luego el resto al azar:* **W + G(R+1)/(L+1)**. Los W primeros dan W−G fallos; faltan G de los L que hay entre R.

La fórmula por estratos quedó a menos de un 4 % del óptimo calculado en 5 casos pequeños (MEDIDO). El recuento exhaustivo con N = 7 confirmó el teorema en los 120 casos.

Ejemplos con la fórmula, N = 1.000 y candidato 2 puntos peor (DEDUCIDO; G y L supuestos):

| Acierto del líder | Certificado mínimo | Primero los fallos del líder | Al azar |
|---|---:|---:|---:|
| 50 % | 50 % | 83 % | 96 % |
| 70 % | 30 % | 76 % | 94 % |
| 90 % | 10 % | 69 % | 83 % |
| 97 % | 3 % | 34 % | 59 % |

**Dónde no se puede:** en bancos difíciles, con candidatos casi empatados o con candidatos que ganan.

### Prueba (MEDIDO)
Digits: 898 ejemplos para entrenar y 899 de banco. «Historia» empieza por los ejemplos en los que más han fallado los modelos anteriores y usa solo resultados ya pagados. El orden no afecta a la garantía. El coste incluye al primer líder y a los que ganan, evaluados enteros.

| Método | 30 candidatos, 30 órdenes | 40 puntos de control | Decisiones distintas |
|---|---:|---:|---:|
| Todo el banco | 100 % | 100 % | 0 |
| Parada exacta al azar | 36,8 % | 99,96 % | 0 |
| Prueba de signos por etapas, riesgo 5 % | 56,1 % | 100 % | 0 |
| Primero los fallos del líder | 24,9 % | 98,8 % | 0 |
| **Historia** | **17,2 %** (de 6,2 a 29,2) | **98,4 %** | 0 |

- De ese 17,2 %, 14,2 puntos son evaluar enteros a los sucesivos líderes. Descartar cuesta un 3,5 % del banco por candidato.
- El orden de llegada manda: con el mejor primero cuesta un 6,3 %; con el peor primero, un 84,7 % (exploratorio, un orden cada uno).
- En los puntos de control casi todos ganan al anterior: solo hubo 2 descartes en 39.
- En los datos sintéticos de desarrollo, historia (40,7 %) y signos (40,9 %) **empatan**. Signos se equivocó 1 vez en 2.900.
- La prueba de signos tenía cinco paradas fijas. Otra secuencial más afinada podría gastar menos.

**Rival que no conviene ocultar: una submuestra fija** (exploratorio, añadido después). Con el mismo 17,2 % no elige a la mejor en el 61 % de los casos, pero pierde de media solo 3,2 ejemplos de 899 (0,36 puntos). A quien le valga «casi la mejor», le basta la submuestra. El certificado vale cuando hay que reproducir la decisión del banco completo: regresiones, auditoría, tablas de clasificación.

**Lo que no certifica:** que el modelo sea mejor en el mundo real. Certifica el resultado del banco. Si las respuestas se generan al azar, solo vale para esa ejecución con semillas fijas.

### Qué se hace ya
- La parada que conserva la decisión (*curtailment*) es CONOCIDA. La usa [un trabajo de 2026 con agentes](https://arxiv.org/pdf/2610.28785), que la atribuye a Alling (1963); leí esos pasajes.
- [Otro trabajo de 2026](https://arxiv.org/abs/2607.08522) anuncia un 80 % menos de coste con pruebas secuenciales (leído el resumen).
- El teorema es elemental y **no lo presento como nuevo**. Lo útil es juntar cota mínima, orden por historia y recibo comprobable.

## 2. Ejecuciones
### Límite (DEMOSTRADO)
**Hipótesis.** K ≥ 2 configuraciones; se elige la que más acierta en la última época E; las curvas pueden tomar cualquier valor entre 0 y 1.

Supongamos que una regla deja a la configuración i sin observar en E y elige siempre bien, sin empates. Si elige i, puede completarse su curva con un valor final menor que el de otra. Si elige j con valor final menor que 1, puede completarse la de i con un valor mayor. En ambos casos falla con los mismos datos vistos. Por tanto, **no hay regla que pare antes y acierte siempre**, salvo que la elegida ya tenga el máximo posible.

*Con hipótesis sí:* si se garantiza que la curva i no puede subir más de rᵢ(e) desde la época e, basta con que vᵢ(e)+rᵢ(e) no supere el valor final de otra. Falta quien garantice rᵢ. En modelos convexos hay cotas: [error de validación a lo largo de la regularización, 2015](https://arxiv.org/abs/1502.02344) (visto en el buscador). En redes profundas no conozco ninguna útil.

### Prueba (MEDIDO): perdemos
300 tareas sintéticas, 9 configuraciones de una red pequeña y 27 épocas. 150 tareas para ajustar y 150 de examen. Fallo: elegir una con más de 1 punto menos de acierto en validación.

| Método | Épocas | Fallos en examen |
|---|---:|---:|
| Todas hasta el final | 100 % | 0 % |
| Reducción sucesiva, con prueba de riesgo ≤ 10 % | **64,6 %** | 6,7 % |
| Nuestra eliminación por margen, misma prueba | 69,4 % | 4,7 % |
| Reducción sucesiva, sin prueba de riesgo | 55,6 % | 12,0 % |
| Eliminación por margen, sin prueba de riesgo | 58,4 % | 12,0 % |

- Una configuración fija, sin buscar, falla al menos en el 28 % de las tareas de ajuste. No cumple.
- Exigir la prueba de riesgo encarece: las versiones sin prueba gastan menos, pero fallan un 12 %, más del 10 % pedido.
- La prueba (Clopper-Pearson, 95 %, corregida por las variantes de cada método) es del ajuste inicial. Pagarla costó entrenar enteras 150 × 9 redes, **gasto no descontado en la tabla**. Solo compensa si se repiten muchas tareas parecidas: con un ahorro del 35,4 %, a partir de unas 424 (DEDUCIDO: 150/0,354).
- [Un estudio de 2024](https://arxiv.org/abs/2404.04111) concluye que la reducción sucesiva y la extrapolación aportan poco o nada frente a parar todas tras un número fijo de épocas (leído el resumen). En nuestra prueba, seleccionar tras unas pocas épocas sin más entrenamiento no cumplió el riesgo; no probé su versión exacta, que después sigue entrenando a la elegida.

## 3. Datos
**Duplicados exactos (DEMOSTRADO).** Si un ejemplo aparece k veces, su suma de gradientes es k veces la de uno. Basta una copia con peso k para tener el mismo gradiente de lote completo. Con lotes al azar o aumentos de datos ya no es el mismo recorrido. Quitar copias *sin* peso cambia el objetivo: puede ser bueno, pero no es «la misma respuesta».

**SVM con pérdida bisagra: basta (CONOCIDO).** El problema es convexo. Si el óptimo tiene multiplicadores αᵢ = 0 fuera de S, los mismos multiplicadores cumplen las condiciones de óptimo usando solo S. Reentrenar con S da el mismo modelo, con las constantes C sin cambiar.

**Con menos no se puede (DEMOSTRADO, si la solución dual es única).** Sea S el conjunto con αᵢ > 0. Si al quitar i de S el modelo siguiera igual, habría otros multiplicadores óptimos con αᵢ = 0. Contradice que sean únicos. S es mínimo entre subconjuntos de ejemplos que conservan el modelo. No es la mínima información en general: guardar el propio modelo puede ocupar menos.

**Prueba (MEDIDO).** Digits, 1.000 ejemplos y cuatro ajustes: los vectores soporte son entre el 36 % y el 51 % de los datos. Al reentrenar solo con ellos, 0 predicciones distintas en 797. Con el mismo número al azar cambia entre el 1,5 % y el 2,9 %. **No es un ahorro del primer entrenamiento:** para saber cuáles eran hubo que entrenar. Sirve para archivar o reentrenar.

**Qué se hace ya.** Hay métodos que descartan ejemplos [antes de entrenar una SVM](https://arxiv.org/abs/1401.6740); dicen llegar a cerca del 90 % en algunos casos (visto en el buscador). En modelos de lenguaje, [quitar duplicados](https://arxiv.org/abs/2107.06499) permite menos pasos con igual o mejor acierto (leído el resumen), sin certificado de respuesta idéntica.

## 4. Producto
**Adaptador.** El núcleo actual no sirve tal cual para la parte exacta: `CORRECCIONES.md` avisa de que ignora `puede_parar` cuando `exacto=True`. No hace falta: basta un contador. Necesita el identificador de cada ejemplo, el acierto o fallo, el total del líder y una tabla de fallos históricos.

**¿Cabe?** Sí (DEDUCIDO). Unos pocos bytes por ejemplo del banco y una suma por resultado, en el ordenador que ya evalúa. En lotes de b se evalúan como mucho b−1 ejemplos de más. No medí el tiempo del adaptador dentro de un sistema real.

**Qué compraría el cliente.** Un conector para su sistema de evaluación que:
1. ordena el banco y para al alcanzar el certificado;
2. entrega un recibo: versión del banco, total del líder y lista de los W fallos, que un tercero puede comprobar;
3. dice antes cuánto puede ahorrar como máximo: 1−W/N por descarte;
4. deja la parada de ejecuciones a la reducción sucesiva y le añade la prueba de riesgo.

**Cliente probable (CONJETURA):** equipos con muchos candidatos, un líder fuerte y evaluaciones caras (agentes, código, jueces humanos). Mal cliente: quien evalúa pocos modelos, con aciertos bajos o casi empatados.

**Cuánto pesa en la factura.** Si evaluar es una parte p del coste y se ahorra s, el total baja p·s. Con p = 10 % y s = 53 %, un 5,3 % (ejemplo, no medida). [Epoch AI](https://epoch.ai/gradient-updates/r-and-d-vs-training-compute) estima que el entrenamiento final fue el 9,6 % del gasto de cálculo en I+D de OpenAI, el 22,6 % en MiniMax y el 12,3 % en Z.ai. El resto incluye muchos experimentos: ahí está el dinero, pero el dato no separa las evaluaciones.

**Energía:** no medida. Menos ejemplos solo ahorran energía si la máquina se libera o se apaga.

## 5. Abierto
- Medirlo con un modelo de lenguaje y un banco reales, en tokens y tiempo; los ejemplos difíciles pueden ser más largos.
- Comparar con una prueba secuencial más afinada.
- Una cota de mejora futura válida para redes profundas.
- Métricas que no sean acierto o fallo. Con notas entre 0 y 1, la suma de lo perdido hace el papel de W, pero no lo he probado.

## Reproducir
`./corre.sh c`, `b`, `a` (desarrollo), `a2` (examen), `a3` (exploratorio), siempre con `../../turno.sh` delante. Resultados en `res_*.json`; criterio previo y cambios en `CRITERIO_PREVIO.md`. Incidencias: el primer intento de A se cortó a los 45 s, por encima de los 30 pedidos, antes del examen; se repitió con menos órdenes. En B, `numpy` dio avisos de desbordamiento en productos de matrices, como los que `nucleo.py` ya trata como falsos en Mac; no lo comprobé aparte.
