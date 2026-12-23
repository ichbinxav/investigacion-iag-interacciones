# Comprobación 4: auditorías 19 a 24

23-12-2026. He intentado tumbar cada fallo grave o medio y cada mejora. No he modificado nada de lo existente; solo escribo este archivo.
«Ejecutado» = lo he repetido yo. «Leído» = solo he contrastado el texto con su fuente. Lo leve va por muestreo.

## Lo que cambia
1. **23: su explicación principal se cae en parte.** Dice que las políticas BM25/TF-IDF no mejoran de forma demostrada al contexto completo. Su propia salida lo desmiente: `bm25_docs`, que recorta más (72,6 %), acierta 119 frente a 91 y pasa la corrección de Holm. Donde ese rival y el filtro conservan toda la evidencia (97 preguntas), el rival, que lee menos, gana 10 a 2 (p = 0,039; subgrupo mirado después).
2. **20: los signos mal puntuados existen, pero no explican la ventaja del prompt corto.** Con los signos correctos (14 variantes sumadas, según LXV) sigue ganando 1.404 a 861. Solo se iguala con un clasificador entrenado sobre el estado interno (1.498 y 1.504; leído).
3. **21: la puerta de riesgo «mejorada» no baja las pérdidas de 10 a 8.** Cambia la referencia. Contra el mismo prompt largo sin calibrar, pierde 110, no 10.
4. **19: la mejora principal aguanta donde el auditor no había probado.** 1.200 simulaciones con semillas nuevas: 85,33 → 81,53 lecturas, máximo 93, 0 errores y 0 abstenciones.
5. **24: el núcleo 1.1 aguanta en repartos no medidos**, con menos ventaja en documentos (−6,9 % en vez de −9,0 %) y algo peor en votos (+3,1 %).
6. **22: buena parte del exceso de fallos con reglas suaves es del filtro de documentos, no del corte.**

## 19. Interacciones, parte 02
| Punto | Resultado |
|---|---|
| LX, cota de redondeo floja | **Confirmado, medio.** Ejecutado: `cota_conjunta.py` con los niveles originales da exactamente lo mismo que `cap.py`. Con 78 lecturas y 10 cambios, 0,00411 → 0,000137. Es margen sin aprovechar, no un error: la garantía original vale |
| XXI, rivales con otro arranque | **Confirmado, medio.** Ejecutado en los tres instrumentos: 16,09, 15,81 y 15,37; al azar 26,48. Matiz: el README ya decía que no acredita superioridad |
| IX, falta el recuento | **Confirmado, baja a leve.** Ejecutado: 332. El informe original ya reconocía que guardar el máximo salía mejor que su método. Las 332 son un mínimo sabiendo la respuesta: se comparan con 4.971, no con 1.784. **Consultando en orden temporal, el recuento necesita 1.063**, frente a 9.666 y 1.784 |
| Mejora de la cota | **Aguanta.** Fuerza bruta propia: 3.500 casos, hasta 5 entradas, 0 violaciones. He seguido la demostración y no encuentro fallo; falta revisión externa |
| Ruta 56/78/93 | **Aguanta.** Riesgo acotado 0,000721. Todo el ahorro está en 10 o más cambios: 22 lecturas menos con 10 y 7 menos con 11 a 15. **Con 9 o menos no cambia nada**, así que la media depende de la mezcla |
| Comparación de XXI | **Aguanta** |
| Recuento de IX y enumeración de VIII | **Aguantan.** VIII ejecutado: 1.887 contextos, pareja 19 y 22 con 259,66 W, mejor terna 360,51 W |

Leves comprobados: VIII y los dos de LXII (5 a 1; 28 a 41 en 143 largos y 5 a 5 en 7 cortos). Ciertos.

## 20. Interacciones, parte 03
| Punto | Resultado |
|---|---|
| Se puntúan otros signos | **Confirmado, baja a medio** (punto 2 de arriba). Ejecutado con el tokenizador de Qwen: 16930 es «+» con salto de línea y 6913 «-» con salto; se puntúan 10 y 12 |
| Referencia rota | **Confirmado, grave** para la meta de «cero pérdidas». El largo acierta 912 de 1.600 y dice «+» el 9,1 % de las veces. Ya era conocido, y LXIII avisa de que ese prompt no es una referencia óptima |
| Umbral de la cascada | **Confirmado, medio.** Salida idéntica: 65 de 300 repartos sin pérdidas |
| Parejas, 11/9 | **Confirmado, medio.** Salida idéntica |
| No se puede repetir desde el paquete | **Confirmado, medio.** Pero el tokenizador de Qwen sí está en el proyecto (`CODEX/work/mac_campaign/model`); faltan los pesos |
| Corte en la mediana, corto y sin ejemplos | **Las cifras salen (1.455 y 1.265), pero solo con clases a medias.** Ejecutado con el corto: con un 70 % de positivas acierta el 78,6 %, peor que no tocar nada (84,7 %); con un 90 %, 60,0 % frente a 81,5 %. No debe usarse como mejora general |
| Prueba en los cuatro tramos | **Aguanta** |
| Puerta de caché | **Descartada como mejora:** 0,00004 dólares. El auditor ya la llama irrelevante |

## 21. Interacciones, parte 04
| Punto | Resultado |
|---|---|
| La puerta protege a un rival malo | **Confirmado, medio.** 1.292 frente a 1.408 |
| Ahorro con caché en grupos mínimos | **Confirmado, medio.** 79 grupos de 2 y 6 de 3 |
| `closure64.py` se para con ceros | **Confirmado, baja a leve.** 4, 29 y 96 de 96. No afecta a ninguna tabla |
| `chat64.py` mezcla modelos | **Confirmado, baja a leve.** Solo pasa si se comparte la caché entre dos chats y no se dice el modelo en ninguno; es un prototipo |
| Cierre corregido | **Aguanta.** Prueba propia: 400 casos con muchos ceros, 7.838 precios, 0 fallos |
| Cierre con muchos documentos | **Aguanta con un matiz.** El «antes» no es solo enumerar: `flow64.py`, del mismo paquete, ya resolvía 10.000 documentos en 0,27 s para **un** precio (leído). Lo nuevo es sacar todos los precios de una vez. Sin prueba de ahorro real |
| Caché del chat | **Aguanta.** Es un parche en memoria; no hay archivo corregido |
| Puerta de riesgo calibrada | **Aguantan los aciertos (1.292 → 1.397), no las pérdidas** (punto 3). Y usar siempre el corto calibrado da 1.456 y gasta menos |
| Puerta de caché que cuenta lo pagado | **Descartada como mejora demostrada.** Con los grupos reales (2 y 3 preguntas) empeora: 0,633 frente a 0,609 y 0,791 frente a 0,739. Solo gana en la simulación, desde 5 preguntas |

Leves comprobados: empate de `flow64.py` y doble llamada con «yes». Ciertos.

## 22. LXVIII a LXX
| Punto | Resultado |
|---|---|
| El lanzador pierde el entorno | **Confirmado, baja a medio.** Ejecutado: el Python resuelto no encuentra numpy. Impide el piloto si se usa un entorno con enlace, pero falla enseguida: `campaign_job.sh` importa torch antes de trabajar, y la campaña completa exige el piloto terminado. No probado en Leonardo |
| El juez mide casi solo el formato | **Confirmado, grave.** Con F1 también gana E: 0,172 frente a 0,135. De las 70 pérdidas exactas, 55 siguen conteniendo la solución. «Contiene» no premia aquí respuestas largas: 13,4 y 13,9 palabras de media, y donde E no es más larga gana 267 a 80. Con soluciones barajadas, 9 y 10 aciertos por azar. Tampoco así hay cero pérdidas: 138 |
| El corte promete de más en 2Wiki | **Confirmado, medio, con corrección.** 26, 45 y 85 fallos frente a 12, 22 y 42. Pero 9 son del filtro de documentos. **Sin ellos quedan 17, 36 y 76** (p = 0,21, 0,06 y 0,0045): solo la regla 20 señala con claridad al corte. Está en su `salida_verifica.txt`, no en su informe |
| «Una sola política» | **Confirmado, medio.** `LXIX/README.md`, línea 51. Ejecutado: 56,6 % y 0 % |
| E frente a B, G y L | **Confirmado, medio** |
| Rivales BM25 flojos | **Confirmado, medio.** Con programa propio: 1.372, 1.326 y 1.374, frente a 3.168 |
| Lanzador corregido | **Aguanta.** Pasan las 7 pruebas; ninguna comprueba este fallo |
| Juez corregido | **Aguanta.** El original se para con las respuestas del Mac por falta de `mean_logp` |
| Corte recalibrado | **Aguanta.** Con 300 repartos: 2,24 % → 1,26 % de fallos y 67,0 → 62,3 % de ahorro. Es cumplir lo prometido a cambio de ahorro |

## 23. politicas_contexto
| Punto | Resultado |
|---|---|
| «Leer menos» está mal atribuido | **Descartado como está escrito** (punto 1). Lo que queda, leve: la frase es incompleta, porque importa qué se quita. La sección 53 ya dice que la mayor parte la da el filtro de documentos y que TF-IDF no mejora |
| Rival de búsqueda flojo | **Confirmado, medio.** 27,7 % de evidencia completa |
| No se dice que el filtro está entrenado | **Confirmado, medio.** Leído. La línea 111 de `IAG_TODO_LO_UTIL.md` (no la 112) lo llama «sencillo», y la 136 del índice habla de «evidencia ya marcada» |
| Rival de dos saltos | **Aguanta en evidencia:** 63,7 % con 366 tokens y 88,9 % con 589. Ejecutado con 2 y 4 documentos |
| Sus aciertos en 189 preguntas | **Las cifras salen (91, 85 y 61), pero no es una mejora:** el subconjunto le favorece, como dice el auditor |
| E en otras 2.855 preguntas | **Aguanta.** 852 → 1.163, y en los dos bancos |
| Programa único | **Aguanta.** 0 de 15.072 huellas y 0 de 66 cifras distintas |

Leves comprobados: salida +0,65 [−0,53; 1,83] y `analisis.py`, que termina en FileNotFoundError. Ciertos.

## 24. Núcleo común
| Punto | Resultado |
|---|---|
| El aviso v1 no salta en votos | **Confirmado, grave.** 6 semillas mías: 0 de 6 |
| Documentos pierde con la regla sencilla | **Confirmado, grave.** 34 de 40 |
| La alarma se olvida al reiniciar | **Confirmado, medio.** En `v2/vigilancia.py` tampoco hay forma de recuperar el estado (leído hoy; sigue en obras) |
| El criterio del 10 % castiga a quien cumple | **Confirmado, medio.** 27,4 % y 22,9 %. No altera lo publicado: la v1 incumple en 2, 0 y 1 repartos de 40 |
| `cota` y `exacto=True` | **Confirmado, medio** |
| `fallo()` antes de la referencia | **Confirmado, medio.** Leído |

| Mejora | Lo del auditor | Repartos o semillas que él no midió |
|---|---|---|
| Selector | −7,7 % en 40. Repetidos 2, idénticos | No quedan |
| Documentos | −9,0 % en 20. Repetido 1, idéntico | **−6,9 % en los 20 restantes**; mejor en 17, peor en 1. Los 40: 0,7935 → 0,7304 (−7,9 %). Pasa del riesgo 1 de 40, igual que la v1 |
| Documentos sin familia propuesta | −5,6 % | −2,7 %; en los 40, −4,1 % |
| Votos (no mejora) | +2,2 % en 12 | +3,1 % en otros 16; en 28, +2,7 % |
| Aviso de cambios | 26 y 38 de 40 | 22 y 27 de 30; 0 falsas alarmas; sobrecoste 17,6 % |

- Frente a la regla fija en los 40 repartos de documentos: gana 11, empata 20 y pierde 9. **Empate, como dice.** De media sigue algo por detrás (0,7304 frente a 0,7214).
- La mitad de la mejora en documentos viene de que el adaptador le propone esa misma regla. En votos conviene quedarse con la v1.
- El mérito del aviso es del detector: con auditoría fija ya avisaba en 36 de 40. La auditoría variable y cortada abarata.
- Auditoría cortada: 0 veredictos distintos de 5.145 y 48,0 → 23,9 votos. Aguanta.
- Garantía: 18 aprendizajes con semillas nuevas, 0 incumplen. Aguanta.
- Defectos del núcleo: aguantan. Arranque de los repartos: aguanta; `repartos.py` baraja la misma lista en cada vuelta (leído).

## Límites de esta comprobación
- No he cargado modelos. Todo lo que depende de respuestas nuevas, pesos, GPU o Leonardo sigue sin medir.
- Las cifras de LXV solo las he leído: el paquete trae su texto, no sus datos.
- Los repartos y semillas nuevos usan los mismos datos y simuladores: miden estabilidad, no valen como datos nuevos.
- No he repetido: `mide_escalera.py` (97 y 93 lecturas), `recalcula_tablas.py` de la 21, `orden_repartos.py`, ni 38 de los 40 repartos del selector y 19 de documentos del auditor (sí la tabla que sale de ellos). Tampoco el intento fallido de selector de la 22.
- Leves: solo los citados. No he buscado fallos nuevos fuera de lo que decían los auditores.
- Incumplí un límite: durante unos minutos tuve una cola de medidas en segundo plano a la vez que otras órdenes mías.
