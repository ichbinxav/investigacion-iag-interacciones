# WeightLab 7 · Resultado provisional
El candidato adaptativo queda dentro del margen flexible en la media agregada de Pythia-70M. No alcanza las dos metas originales ni demuestra equivalencia estadística. Tampoco se replica el resultado en los modelos mayores.

| Comparación en WikiText-2 | Predicciones | PPL de referencia | PPL candidata | Aumento relativo | IC 95 % exploratorio |
|---|---:|---:|---:|---:|---:|
| Cuatro grupos | 24 192 | 114,74 | 117,07 | 2,0295 % | 1,375–2,714 % |
| Sin el grupo histórico | 16 128 | 114,68 | 117,29 | 2,2814 % | 1,468–3,157 % |
| Última comprobación | 3968 | 110,43 | 112,27 | 1,6633 % | 0,310–3,087 % |

Candidato de 24 206 911 bytes, 2,749745 bits por parámetro. La referencia es E8 protegida, 3,92072 bits por parámetro, el control local más exigente disponible. La escala adaptativa ocupa 20 bytes adicionales. Frente a la escala única, mejora la perplejidad agregada alrededor de 0,11 %. En LAMBADA solo se ensayó la variante de temperatura global, que obtuvo 21 aciertos de 256. No se ha medido una mejora de velocidad. Las dos trayectorias añaden cálculo.

En Pythia-1B la mejor variante probada entre las de bajo presupuesto usa 2,74742 bits y protege las capas extremas. En 1024 predicciones dio 30,65 frente a 25,25 (+21,36 %). SmolLM2-360M solo recibió la corrección escalar encima del modelo previo de 2,49 bits. Dio 70,59 frente a 23,30 en 4080 predicciones. Se comparan variantes distintas entre arquitecturas. La diferencia no permite atribuir el fallo únicamente al tamaño.

## Qué abrir
- RESULTADOS.txt y allstats.py contienen los resultados y su cálculo a partir de pérdidas guardadas. Los datos consolidados están al final de la tabla. La comparación contra GPTQ local usa las tres primeras muestras y la variante de escala fija.
- METHOD.md detalla los supuestos, derivaciones y límites. PRIOR.md resume los antecedentes.
- REPLAY.md contiene las instrucciones. reader.py carga la versión final. Los pesos 70_frozen.bin, groups.fix, tokens.fix, scale.fix y adaptive.fix son necesarios para reproducirla.
- La carpeta smol contiene código y resultados. Para evitar duplicar modelos grandes solo se incluyen los pesos completos de 70M junto con las referencias de 70M. Las pruebas mayores incluyen programas, huellas y métricas.
