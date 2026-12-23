# Arbitraje: IA (inferencia, entrenamiento, móvil) y bases de datos

## Resumen
- Me llegaron cuatro trabajos y los cuatro traen resultado. **En esta lista no hay ningún null**; no sé si falta alguno de fuera de ella.
- **Una demostración es falsa:** la minimalidad de los vectores soporte (ia_entrenamiento). Contraejemplo de cinco puntos abajo.
- **Cinco huecos:** el techo del 50 % en votación, cómo se cuentan los fallos del rival en los empates, el límite sobre curvas de aprendizaje, el «riesgo cero» del móvil y el alcance de su minimalidad.
- Lo demás que comprobé se sostiene, casi siempre con ahorro pequeño o nulo frente al mejor rival. **Ninguno demuestra ahorro de energía o dinero**, y ninguno lo afirma.
- Dónde hay certificado doble («basta» y «con menos no») que resiste: votación con ganadora única, descarte de candidatos y sumas con umbral. En los tres, el mínimo es el del certificado o el de esa información concreta, no el del problema en general.

Leí los cuatro informes enteros, sus criterios y sus programas. Rehíce cuentas con [comprueba.py](comprueba.py) (10 s; criterio previo en [CRITERIO.md](CRITERIO.md), salida en [comprueba.json](comprueba.json)). No repetí las simulaciones completas ni la prueba con Qwen.

## 1. ia_inferencia
| Afirmación | Veredicto | Motivo |
|---|---|---|
| Certificado: ventaja mayor que lo que falta | Se sostiene | Prueba correcta para «será la **única** ganadora» |
| El ahorro sin riesgo es siempre menor del 50 % | **Hueco** | Vale para ganadora única, pero el programa da por buena cualquiera de las empatadas. Para eso basta ventaja **≥** lo que falta: con 20 iguales de 40 se para, y el ahorro es justo del 50 % |
| ClipAudit con riesgo ≤ 0,93 % | Se sostiene | Prueba revisada paso a paso; mi recuento da 0,924 % en 20-20. Es suficiencia, no mínimo |
| 68 %, 82 % y 46 % de los tokens | Se sostiene | Coincide con los archivos. Mezcla y longitudes inventadas; el 46 % se añadió tras ver el examen |
| Contar por llegada rompe la garantía | Se sostiene | El caso usado es un empate 20-20, donde dar cualquiera es válido según su propia referencia. Pero con 21 largas y 19 cortas falsas ocurre igual: las 10 primeras son falsas (DEDUCIDO) |
| Adaptive-Consistency falla el 12,6 % y el 1,55 % «en empates» | **Hueco** | Mismo defecto: cuenta como fallo dar una de las dos ganadoras |

**Consecuencias.**
- Por usar la regla estricta, la exacta gasta de más: en mi mezcla de dos respuestas, 69,5 % de los votos frente a 66,2 % aceptando coganadora (MEDIDO; no es comparable con sus tokens).
- Fallos con ganadora única, peor caso 19-20 (cálculo exacto): Adaptive-Consistency 0,95, **9,9 %**; con 0,99, **1,18 %**; ClipAudit, 0,67 %. El fondo se mantiene: ese rival no garantiza el 1 %.
- **Rival flojo:** faltó calibrar el umbral de Adaptive-Consistency. Con 0,9927 cumple el 1 % y gasta lo mismo que ClipAudit (47,8 % y 47,9 % de los votos en mi mezcla). La ventaja es calibrar, no la regla.

## 2. ia_entrenamiento
| Afirmación | Veredicto | Motivo |
|---|---|---|
| W fallos bastan y son necesarios para descartar | Se sostiene | Prueba correcta y conocida. Mínimo del certificado, no del método |
| 17,2 % frente a 36,8 % en digits; 98,4 % en puntos de control | Se sostiene | Rehecho: 17,24 % y 36,82 %. Ver avisos |
| Sin hipótesis no se puede parar una ejecución | **Hueco** | Falta una excepción |
| La eliminación por margen pierde | Se sostiene | 69,4 % frente a 64,6 %, según sus archivos |
| Ningún subconjunto propio de los vectores soporte conserva el modelo | **Falso** | Contraejemplo |
| La parada que conserva la decisión ya se usa | Se sostiene | Leído en el PDF: la aplica y cita a Alling (1963) |

**Contraejemplo SVM (DEMOSTRADO y comprobado).** Núcleo lineal, C = 0,5. Clase +: (1,1,0), (1,−1,0), (0,0,0). Clase −: (−1,0,1), (−1,0,−1).
1. Con los cinco puntos, los multiplicadores 1/8, 1/8, 1/2, 3/8, 3/8 (en ese orden) cumplen Σαy = 0 y dan w = (1,0,0), b = 0. Los cuatro puntos de fuera están en el margen y (0,0,0) lo viola con α = C. Son óptimos.
2. La solución dual es única: w y b lo son, el violador tiene α = C obligado y los otros cuatro son afinmente independientes. Los cinco son vectores soporte.
3. Sin (0,0,0), los multiplicadores 1/4, 1/4, 1/4, 1/4 dan **el mismo w y b**. Sobra un vector soporte. ∎

*El error:* al reentrenar sin i, los multiplicadores no tienen por qué ser óptimos del problema completo si i violaba el margen. La prueba sí vale si ningún vector soporte viola el margen. La suficiencia («bastan») sigue en pie. Además, que el conjunto de vectores soporte no siempre es mínimo ya se conocía ([Downs y otros, 2001](https://www.jmlr.org/papers/volume2/downs01a/downs01a.pdf), visto solo en el buscador; allí se cambian los multiplicadores sin reentrenar).

**Hueco en las curvas.** Si todas las demás terminan con 0 aciertos, elegir la que queda sin terminar acierta siempre. Falta esa excepción, simétrica a la del máximo. En la práctica no cambia nada.

**Avisos sobre el 17,2 %.**
- Las 870 decisiones salen de 30 modelos reordenados: como mucho 435 parejas distintas. Y «0 distintas» lo impone el teorema; no es evidencia adicional.
- La prueba de signos estaba mal armada: tras su última etapa leía todo. Con parada exacta baja del 56,1 % al **36,3 %**. No supera a «historia»; añadida a «historia» no aporta nada (17,2 %).
- El suelo del certificado en esa prueba es el 15,1 % (está en `res_a.json`, no en el informe): quedan solo 2,1 puntos por ganar.

## 3. ia_movil
| Afirmación | Veredicto | Motivo |
|---|---|---|
| tau aprendido: riesgo ≤ 1/(n+1) por respuesta | Se sostiene | Prueba correcta como teorema. Aquí no se cumple la hipótesis: 32 respuestas de 4 documentos, como avisa |
| Minimalidad: al menos B filas, la regla B+1 | Se sostiene | Solo si de la fila se conocen **la nota y la norma**, como dice la afirmación |
| «Mínimo entre métodos que usan ese mismo resumen» | **Hueco** | El resumen guarda más: los códigos de 2 bits acotan cada componente del error, así que no puede apuntar a cualquier lado. Otro método con el mismo resumen podría abrir menos |
| 32,9 % de los bytes, como mucho 1 palabra distinta | Se sostiene | Coincide con los registros. Empata con el rival de 16 filas |
| «Riesgo cero» leyendo el 60,2 % | **Hueco** | Ver abajo |
| Solo pesa en modelos diminutos | Se sostiene | Cuentas rehechas; el 4-5 % en 3B depende del ancho supuesto (me sale 3-5 %) |
| 45 MB en memoria en vez de 137 | Sin comprobar | Es conjetura y así se etiqueta |
| Ahorro de tiempo de cerca del 50 % en esa capa | Sin comprobar | No lo repetí; máquina ocupada y unas 60 palabras |

**Por qué «riesgo cero» no está demostrado en el programa.** La norma guardada (`prepara.py`) mide solo el error de los 2 bits. Faltan dos redondeos: el de las 64 coordenadas a 8 bits y el del estado en `mide.py`. Ejemplo: una fila cuyo resto sea nulo tiene norma guardada 0, pero su nota aproximada puede no ser exacta. Entonces |s − a| ≤ r es falso y tau = 1 podría cerrar la fila ganadora. Se arregla sumando esas cotas, con lo que leería igual o más del 60,2 %. En sus 41 palabras no hubo fallos. **El caso con tau aprendido no se ve afectado**, porque no necesita que la cota sea rigurosa.

## 4. bases_datos
| Afirmación | Veredicto | Motivo |
|---|---|---|
| Suficiencia y mínimo exacto con intervalos por bloque | Se sostiene | Prueba revisada; depende de que los bloques sean independientes |
| Cota inferior al parar; probó el mínimo en el 17,6 % | Se sostiene | Rehecho: 17,58 % de 1.018 casos |
| Con mínimo cero, ganar por un 10 % ahorra cerca del 10 % | Se sostiene | Prueba correcta; solo con bloques parecidos |
| 1,057 veces el mínimo; 2,0 % mejor; pierde en 215 casos | Se sostiene | Rehecho: 55,55, 56,69 y 52,53; 215 casos |
| Riesgo del 1 %: 5,5 % con 65.536 bloques | Se sostiene | Ver aviso |
| No es nuevo: TRAPP y PilotDB | Se sostiene | Comprobado en ambos textos |

**Avisos.**
- Si se elige por tabla el mejor de los dos rivales con parada (56,3 %), la ventaja propia baja del 2,0 % al **1,4 %**.
- En la prueba con riesgo, la estimación inicial usa la media verdadera (0,3), que un cliente no tendría. Fueron 20 repeticiones: 0 errores no confirma por sí solo un riesgo del 1 %. La garantía viene del teorema citado, no de esa prueba.

## Qué corregir
1. ia_entrenamiento: retirar la minimalidad de los vectores soporte o exigir que ninguno viole el margen; añadir la excepción de las curvas.
2. ia_inferencia: decidir si la referencia es «única ganadora» o «una de las más votadas», y usar la misma en teorema, programa y tablas; añadir Adaptive-Consistency calibrada.
3. ia_movil: sumar los redondeos a la norma, o no decir «riesgo cero»; limitar la minimalidad a «nota y norma».
4. bases_datos: citar también el 1,4 % frente al mejor rival por tabla.

## Sin comprobar
Tiempos, prueba con Qwen, curvas de entrenamiento desde cero (incluidos los avisos de desbordamiento), y las fuentes no citadas aquí. Con extractor automático coinciden las cifras de [MARS](https://arxiv.org/html/2606.12935), [Google](https://arxiv.org/html/2508.15734v1), [Epoch AI](https://epoch.ai/gradient-updates/r-and-d-vs-training-compute), [PilotDB](https://arxiv.org/html/2503.21087v1) y [el índice aproximado](https://arxiv.org/html/2608.27460); de [ClipAudit](https://arxiv.org/abs/1701.08312), solo el resumen.
