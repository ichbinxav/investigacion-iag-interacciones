# Comprobación 1: auditorías 01 a 06

23-12-2026, de 12:03 a 12:25. He intentado tumbar cada fallo grave o medio y cada mejora, repitiendo las órdenes o con otras semillas. No he tocado ningún archivo existente.

## En resumen

- **Las cifras de los auditores son casi todas reales. La gravedad, a menudo, no:** ninguno de los fallos «graves» se queda en grave.
- **Lo más importante es nuevo:** la tanda v4 ha acabado (12:08) con dos problemas que nadie había visto.
  1. **El tope de 30 s ya ha saltado dos veces por debajo de 30 s cobrados.** Vida 5 de la Inventora, mundos 90 y 97: 18,3 y 17,5 s cobrados. La máquina vuelve a como estaba antes del mundo y pierde lo aprendido. Los auditores 03 y 04 escribieron «sin errores ni topes»; era cierto entonces, ya no.
  2. **La Memoria de la vida 5 se quedó en 6 mundos de 100**, parada desde las 11:16, cuando se llenó el disco. Esa vida no se puede comparar con la Memoria hasta relanzarla.
- **Con la tanda acabada, la Inventora no sale a cuenta** (tabla más abajo).

## v4 acabada: ahorro de la Inventora

| Frente a | Vidas | Observaciones | Coste total (0,02 s por observación) |
|---|---|---|---|
| Memoria | 5 | **+14,6 %** [+9,7 a +19,3] | **−6,3 %** [−12,0 a −0,8] |
| Compresor | 6 | +6,5 % [+2,1 a +10,7] | **−17,6 %** [−25,1 a −10,6] |

Es práctica, y la CPU se midió con el Mac cargado. La Memoria gasta más observaciones que el Compresor en las 5 vidas. En v3 tampoco ganaba a la Nueva (−2 % en «cerca», +3 % en «cadena», 2 vidas).

## Confirmados

Entre paréntesis, la gravedad que puso el auditor si la cambio.

| Nº | Gravedad | Qué | Cómo lo he comprobado |
|---|---|---|---|
| 01 | media | `RESULTADO.md` dice que las fechas apoyan la ceguera. No la apoyan: examen congelado a las 7:09, agente modificado hasta las 7:56 | `stat` |
| 01 | leve (media) | La alarma genérica empieza en el 15 % de fallos | Leído y medido. `RESULTADO.md` ya reconoce que falla ahí. La causa principal es otra: ver descartados |
| 02 | media | La dispersión supuesta (0,55) es menor que la de práctica (0,62 a 0,90). Con 0,85, el paso 1 baja de 90 a 73 % | `mide_practica.py` y simulación propia |
| 02 | leve (media) | Si la Inventora ahorra un 10 % sin biblioteca, el paso 1 pasa el 55 % | Simulación propia: 55 %. El 10 % es un supuesto: con biblioteca ajena, en v3 ahorra −3 % |
| 02 | leve (media) | «Positivo en los 4 tipos» se pasa un 25 % de las veces con un tipo nulo | `potencia2.py`, salida idéntica. `REGLAS.md` no promete nada tipo a tipo |
| 02 | media | La regla de falsas alarmas no tiene límite absoluto | Simulación propia con alarmas correlacionadas: 53 % con tasa del 10 % |
| 02 | media | El 960 decide el tamaño del ahorro cuando la Nueva se satura: 59, 76 u 86 % | `mide_practica.py`. El signo no cambia |
| 02 | leve (media) | Los segundos de CPU varían con la carga | `reloj.py`: hasta 1,5 veces (él, 1,85). Las reglas ya piden alternar máquinas en el mismo proceso, que lo reduce |
| 03 | media | El ahorro no paga el cálculo | Tabla de arriba |
| 03 | media | La Memoria es un rival flojo | Tabla de arriba |
| 04 | media (grave) | `resumen.py` se rompe con 12 vidas | Ejecutado: 11 bien, 12 y 24 `IndexError`. Avisa al romperse y es una herramienta de práctica |
| 04 | media (grave) | `resumen.py` tira los mundos sin todas las máquinas | Ejecutado: 20 de 96 mundos de v3 |
| 04 | media (grave) | `resumen.py` cuenta 960 si falla el rival | Simulación: ahorro falso del 8 %. No ha cambiado ninguna cifra: los dos topes de v4 son de la Inventora |
| 04 | media (grave) | Faltan programas para controles obligatorios | Leído. Es trabajo pendiente, no un error, pero **impide lanzar la prueba** |
| 04 | media | El tope incluye trabajo que no se cobra | Ejecutado: cae con 0,36 s cobrados de 1. Es lo que mejor explica los dos topes de v4; no he repetido esos mundos |
| 04 | leve (media) | Una copia puede aprender de las preguntas | Tramposa: 0,99 con 15 observaciones. Ninguna máquina lo hace: he pasado el detector también a Inventora, Compresor y Memoria ya vividas, 2 mundos cada una |
| 04 | leve (media) | `cerca()` repite parejas y reparte mal | 9 de 144 en 6 vidas (6 %; él, 10 % en 12). Reparto desigual en 3 de 6. Solo mundos de práctica |
| 04 | media | Se aprueba un mundo sin saber la ley nueva | v4 acabada: 99 de 867 (11 %) |
| 04 | leve (media) | `coste_ajeno` no sirve | v4: 960 en 744 de 867. Solo lo imprimen dos programas auxiliares |
| 05 | media (grave) | Q22 falla con ruido | Semilla nueva: 15, 85 y 99 % de tareas mal con ruido del 1, 5 y 10 %. `INFORME.md` ya avisa de que solo se probó sin ruido |
| 05 | media (grave) | `a0`, `a3`, `a6` y `a7` leen una carpeta borrada | `a3` ejecutado: `FileNotFoundError`; la ruta está en los cuatro. Sus resultados se conservan y se repiten |
| 05 | media | Contadores de Q17, Q18 y Q25 que no pueden fallar | Q17 y Q18, sabotaje repetido: siguen en 0. Q25, solo leído |
| 05 | media | «Menos de 1 falsa de cada 500» no vale en general | Salidas guardadas: 1 de 56 en Q14; 84 % aceptadas en Q15 con un punto cambiado |
| 06 | leve (media) | «Probar los seis órdenes da 579» es impreciso: así salen 585 | `t1` repetido. También está en `IAG_TODO_LO_UTIL.md:85` |

## Descartados

- **01, «la revisión no se puede rehacer con lo guardado».** Sí se puede. `recuento.py` crea `todo.json`, `gen.py` los mundos y `cabe.py` los `cabeB_*.json`; solo hay que cambiar una ruta fija. Con eso `fin.py` y `comp.py` funcionan, y el reparto sale igual que `g3.json` en los 8 mundos de F4, F6 y F9 de 7 vidas. No lo he rehecho en las 60.
- **01, que el umbral del 15 % «explica buena parte» del 11 de 100.** Con la hipótesis que falta solo se pasa de 25 a 46 avisos en 500 mundos nuevos (del 5 al 9 %), y nada con ruido. El límite principal son los datos.
- **04, «el aviso ITIMER_PROF llega un 33–43 % tarde».** No lo reproduzco: 27 pruebas con límite de 1 o 2 s, todas a 0,01 s o menos. Yo tenía menos carga (12 frente a más de 30), así que puede depender de ella.
- **06, «el ahorro cero solo vale con 3 bits» como fallo de `phi/INFORME.md`.** La cifra es correcta, pero el informe habla de PHI‑95/98, que es de 3 bits. La línea 120 («un buen Gauss también da 579») es cierta.

## Mejoras que aguantan

| Nº | Mejora | Mi medida, antes → después |
|---|---|---|
| 01 | `alarma_rara.py` | 500 mundos nuevos: 25 → 46 avisos; sin ruido, 23 → 44 de 120. Falsas alarmas: 0 → 0 de 1.100 |
| 01 | La misma, con el agente completo | 65 mundos nuevos sin ruido: 9 → 16. Falsas: 0 → 0 de 100 |
| 01 | Intervalo por familias | [+2,46 a +4,42] → [+1,37 a +5,47] |
| 01 | Frase sobre las fechas | Correcta; sin aplicar |
| 02 | 24 vidas sin biblioteca | 55 → 75 %; con la dispersión de práctica, 73 → 90 % |
| 02 | Falsas alarmas, nunca más de 12 | 53 → 0 % con tasa del 10 %. Con tasa del 2 % también baja de 56 a 41 % |
| 02 | Confirmar el 95 % con otras 600 predicciones | 33 → 9 % de marcas falsas |
| 02 | Límite por tipo, solo para la frase «los 4 tipos» | 25 → 0 % de falsos (su programa, salida idéntica) |
| 02 | Prestar cada Inventora a una sola vida | Solo aclara la regla: el «28 %» es un reparto que el código actual no usa |
| 03 | Arreglo de `nci` | Peso 0,714 → 0,500. Sin efecto medido en acierto |
| 03 | `prueba_rellena.py` | Semilla nueva: 171 hipótesis, error máximo 0,0007 nats |
| 04 | `resumen2.py` | 24 vidas, pares completos, empates, paso 2 y Welch: todo repetido |
| 04 | `examinador2.py` | No cae con poco cobrado. Mismo resultado en 5 mundos, dos de ellos con Memoria y Compresor ya vividas y misma biblioteca al acabar. Con la Inventora vivida no acabó en 39 s. **Es la que más urge** |
| 04 | `mundos_corregido.py` | Vidas 1 a 4: 8 parejas repetidas de 96 → 0; reparto siempre de 4 |
| 04 | `examina2.py` | Examina una vida sin biblioteca (1 mundo). Guarda en `exsin_*`, que `resumen2.py` no lee: falta unirlos |
| 05 | `memoria_ruido.py` | Semilla nueva: 15, 85 y 99 % mal → 0, 0 y 0,1 % (1 de 1.000), dentro de lo garantizado. He repasado la demostración y es correcta |
| 05 | `cota_memoria.py` | Semilla nueva: 108.992 → 107.177 preguntas; suelo 105.236 |
| 05 | Copias de `a3`, `a6`, `a7` y `corre_originales.py` | Las tres dan lo guardado; 23 de 23 originales funcionan |
| 05 | `sabotaje.py` | Repetido, igual |
| 06 | `t1`, `t2`, `t3` | `t1` y `t2` idénticos. `t3` con 500 matrices nuevas: +6,9 % (él, +6,7 %) |

**Ajuste a la 05:** no conviene decir «0 errores» a secas; la garantía es «como mucho delta». En la prueba dura con delta 0,20 me sale hasta un 8,0 %, por encima del 5,8–6,5 % publicado y dentro del límite.

## Qué haría ahora

1. Relanzar la Memoria de la vida 5 de v4.
2. Usar `examinador2.py` antes de la siguiente tanda, y anotar que los mundos 90 y 97 de la vida 5 no enseñaron nada a la Inventora.
3. Programar los controles que faltan antes de congelar los mundos.

## Lo que no he mirado

- **Leves, solo por muestreo.** Comprobados: los cuatro de la 01; miradas repetidas y préstamo de la 02; `nci`, `_entera` y `_rellena` de la 03; el acceso al mundo oculto de la 04; Q08 de la 05. El resto, no.
- De la 03, no he repetido sus pruebas descartadas ni la «sospecha» sin decidir.
- No he repetido el examen del agente (solo 2 mundos, idénticos salvo el tiempo), ni `techo.py`, ni los programas originales de `phi/busqueda_circuitos`.
- Las simulaciones de la 02 usan el mismo modelo normal que `tamano.py`: no prueban que ese modelo sea bueno.
- No he abierto `phi_core/universos` ni OneDrive.

Mis temporales (unos 4 MB) están en `/private/tmp/claude-501/s/366774785156/scratchpad/compr1` y se pueden borrar.
