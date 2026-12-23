# Auditoría total

23 de diciembre de 2026, 12:50. Reúne los 39 informes de parte, las 7 comprobaciones, `CONTRADICCIONES.md` y `HUECOS.md`. No se ha cambiado ningún archivo original.

**Cómo leerlo.** «Confirmado» significa que una segunda parte intentó tumbarlo y no pudo, o que lo he repetido yo hoy (marcado **[hoy]**). Lo que solo miró una parte va marcado «una sola mirada». Las rutas sin más son de `auditoria/`.

## Lo principal

1. **Las cuentas son fiables.** Casi todo lo recalculado sale igual y nadie encontró cifras inventadas ni fugas demostradas entre ajuste y examen. Los errores están en las conclusiones: rivales flojos, condiciones que no se dicen y documentos atrasados.
2. **PHI CORE no está listo para congelar.** Un lenguaje que declare mal sus probabilidades gana siempre y la máquina se fía de él. El arreglo ya está escrito y funciona en la versión actual **[hoy]**, pero tiene un precio que hay que medir.
3. **La Inventora ahorra observaciones, pero gasta más en total.** Con las seis vidas de v4, un 13,6 % menos de observaciones que la Memoria y un 7,6 % más de coste total **[hoy]**.
4. **Lo que falta sigue siendo lo mismo:** nada de lo auditado muestra a la máquina creando formas de ley que nadie le dio. No hay una IAG ni prueba de avance hacia ella.
5. **El disco está al límite:** 1,3 GB libres **[hoy]**. Hoy ya se llenó a las 11:16 y mató una de las vidas de v4.

## 1. Qué está bien

| Trabajo | Qué aguanta |
|---|---|
| `agente_conjunto` | Sus tres criterios: 300 de 300, 0 de 300 y +1,73 puntos. Fuera de su biblioteca no hay ventaja demostrada |
| `automejora` | El diseño es serio y las cuentas del motor son correctas, salvo un detalle en `nci`. El examen trata igual a todas las máquinas |
| `ventanas` | La demostración: sin huecos, y 13,96 millones de cadenas comprobadas con otro método |
| Interacciones XLIV | La teoría, ahora con cotas más estrechas |
| Teorema general de Interacciones | Correcto. Solo falla su ejemplo numérico |
| Cognition Zero H65, H130 y H140 | H65 ahorra por guardar lo explorado, no la respuesta. En H140, dos estímulos fijos separan las 2.632 leyes |
| `leyes_nuevas` | 0 falsas alarmas en 810 mundos y 781 de 810 leyes ajenas detectadas |
| `precision_certificada` | La garantía es correcta: ninguna decisión cambiada en 3.000 estados |
| `compensacion_05B` | Compensar mejora con los mismos bytes: −52,9, −11,1 y −2,3 % de perplejidad a 2, 3 y 4 bits |
| 64 estados frente a 4 | Demostrado en perplejidad, con compensación: −15,0 % a 2 bits y entre −2,9 y −3,9 % a 3 |
| `wl28_salida` | Gana a Q5_K calibrado en los seis idiomas de calibración y pierde fuera. Ahorra un 0,8 % del modelo |
| `exl3_05B` | «No ganamos a EXL3» es la conclusión correcta |
| `votos_cifar10h` | Parar por ventaja ahorra cerca del 73 % a igual calidad |
| `piloto_revision` | La garantía se cumple: falla menos del 5 % prometido (una sola mirada) |
| `dano_conjunto` | Aguanta en lo mirado, que es poco (una sola mirada) |

## 2. Qué está mal (solo lo confirmado)

### Grave

| Dónde | Qué pasa | Informe |
|---|---|---|
| `agentes/piloto_revision/PROTOCOLO_CLIENTE.md:27` | Promete el certificado «unas 9 de cada 10 veces». Con un revisor que detecta el 80 % sale el 62 %; con el 58 % medido en CIFAR-10H, el 5 %. Cuenta exacta propia **[hoy]** | HUECOS |
| `nucleo_comun`, versión 1 | El aviso de cambios no salta en votos (0 de 40) y en documentos pierde por más del 3 % en 34 de 40 repartos. Ya se sabía | 24 |
| `agentes/cz_h110_h120/INFORME.md`, sección 2 | «El rival con signo gana a H120» es falso: no cobra el cálculo que le da ventaja | 13 |
| H115 | Entrega modelos falsos sin avisar si la rama no toca la primera celda: 14 de 14 en semillas nuevas | 13 |
| H98 | Fuera de su catálogo acepta programas falsos en el 62,9 % de las tareas | 12 |
| `interacciones_recuperadas`, XXXVII | El 12,3 % de ahorro desaparece con todas las reglas del propio programa. Frente a la mejor fija es un 6,6 %, no un 21,2 % | 17 |
| WeightLab 22, `run_model.py:70` y `81` | La regla de sensibilidad borra la diferencia entre matrices, que es lo que debía medir. Visto en modelos mini; en Qwen no está medido | 28 |
| `IX_Lanzar/final_frontier.py` (CODEX) | Juzga por coincidencia exacta y mide casi solo el formato | 22 |
| Interacciones LXIII | «Cero pérdidas» se mide contra un prompt largo que casi siempre contesta «negativo». Ya se sabía | 20 |

### Medio, por asunto

**PHI CORE y automejora**
- `phi_core/nucleo.py` no comprueba que un lenguaje dé probabilidades honradas. Con uno tramposo: gana 20 de 20, se declara fiable y acierta 0,20 **[hoy, versión `7ccc1ea8…`]**. En los lenguajes de verdad no se ha visto ese fallo; solo se miraron 3 mundos.
- `phi_core/HUELLAS_1245.sha256` ya no cuadra con `nucleo.py`: se editó después **[hoy]**. El cambio está solo en `examina`.
- La Inventora sale más cara (0,02 s por observación, las 6 vidas completas) **[hoy]**:

| Ahorro de la Inventora | Observaciones | Coste total |
|---|---|---|
| Frente a la Memoria | +13,6 % [9,1; 18,0] | **−7,6 %** [−13,3; −2,2] |
| Frente al Compresor | +6,5 % [2,1; 10,7] | **−17,6 %** [−25,1; −10,6] |

  Es práctica, con el Mac cargado. Si se repitiera en la prueba, fallaría «¿Sale a cuenta?».
- La Memoria es un rival flojo: gasta más observaciones que el Compresor en las seis vidas.
- `util/resumen.py` se rompe con 12 vidas o más, tira mundos (usa 20 de 96 en v3) y cuenta mal los errores del rival. No ha cambiado ninguna cifra publicada.
- El tope de 30 s incluye trabajo que no se cobra. Dos mundos de la vida 5 cayeron con 18,3 y 17,5 s; que esa sea la causa es una deducción.
- Faltan programas para controles obligatorios: mundos antiguos, falsas alarmas y segunda vida.
- La potencia de la prueba se calculó con poca dispersión. Con la de práctica y un ahorro del 25 %, el paso 1 pasa el 73 % de las veces, no el 90 %.
- Las fechas no prueban que el examen de `agente_conjunto` fuera a ciegas: el agente se tocó hasta 47 minutos después de congelarlo.

**PHI y Cognition Zero**
- Q22 falla con ruido: 15, 85 y 99 % de tareas mal con un 1, 5 y 10 % de respuestas erróneas.
- «435 frente a 500, un 13 %» es un 3,6 % frente a un plan que también sabe parar.
- «La memoria no compensa por debajo del 20–25 %» vale solo para el programa Q22.
- PHI-153: una lista fija de experimentos bien puestos iguala a elegir. Elegir gana con ruido en la medida y muchos experimentos.
- H90: «con 16 lecturas no falla ninguno» contaba cuatro defectos por mundo. Con uno solo se escapa el 22,6 %.
- H95: contando la biblioteca, la memoria ocupa más (135,08 frente a 127,87 bytes por mundo).
- H107 y H99 ganan frente a rivales flojos.
- El control sin certificado de `leyes_nuevas` mezcla dos varas. Con una sola da 26 falsas alarmas, no 0.

**Compresión**
- WL27 pierde ante un Q4_K calibrado más pequeño: +0,60 % [0,04; 1,16] de daño.
- El ahorro del códec a 4 y 5 bits (0,20 y 0,12) sale de unir puntos con rectas: es prácticamente cero. A 3 bits se mantiene.
- Pythia: +2,99 % son 8 ventanas. Con las 63 es +6,20 %.
- WL28 perjudica a las palabras no protegidas y no se comparó con contar palabras, que se queda cerca.
- El certificado sin riesgo de `precision_certificada` gasta más que leer el archivo exacto: 6,30 frente a 4,95 bits.
- «`sensitivity` es ruido» no está demostrado, y lo contrario tampoco: el interruptor cambia dos cosas a la vez.

**Contexto y CODEX**
- Con el prompt real, B, E y L ahorran 58,7, 59,1 y 58,7 %: no llegan al 60 %.
- El corte del selector falla más de lo prometido en 2Wiki, porque se calibró sin el filtro de documentos delante.
- `launch_control.py:210` pierde el entorno de Python. La campaña de GPU arrancaría sin sus paquetes. No probado en Leonardo.
- En `selector_contexto`, el ahorro de parar por umbral es −15,7 % de mediana, con un intervalo que incluye el cero (una sola mirada).

**Trazabilidad**
- 87 programas llevan escrita una carpeta temporal: 43 en `compensacion_05B`, 25 en `rondas_05B`, 9 en `phi/`, 8 en `exl3_05B` y 2 en `combinado_05B` **[hoy, por búsqueda de la ruta]**. Donde se probó, ya no existe y el programa falla. El códec no se puede volver a ejecutar desde su carpeta.
- `IAG_TODO_LO_UTIL.md` y la matriz de Interacciones dan por perdidos originales que ya están en Descargas.
- El experimento de `codec_contra_estandar` no se puede repetir: falta su carpeta `decisivo`.

### No repetir: estaba en algún informe y se cayó

- «Las falsas alarmas de PHI-152 son 11 veces más»: salen 13 por 200.000 pasos, frente a las 8 publicadas.
- «El aviso `ITIMER_PROF` llega tarde»: 8 de 8 a su hora.
- «Leer menos no ayuda»: `bm25_docs` sí mejora al contexto completo, 119 frente a 91.
- «Seis políticas sin medir»: están medidas.
- «64 estados sin demostrar en perplejidad»: está demostrado con compensación.
- «Nadie juntó los borrados posibles»: la lista está en `agentes/ESTADO_resto.md`.
- El 0 % de fallos en silencio del sondeo por matriz de H90: solo vale para un tipo de excepción.

## 3. Mejoras listas, con su medida

«Lista» quiere decir programada en una copia y vuelta a medir por otra parte. **Ninguna se ha probado dentro de PHI CORE**, salvo la primera, y esa con leyes de juguete.

| Nº | Mejora | Antes → después | Archivo |
|---|---|---|---|
| 1 | Exigir a la ley que prediga mejor que no saber nada, con al menos 3 episodios de comprobación | Con el lenguaje tramposo, acierto 0,20 → 1,00 **[hoy]**. **Precio** (leído): con episodios largos, una ley cierta no llega a «fiable» con 100 observaciones | `phi_core/pruebas/revision_nucleo.py`, arreglo `fia` |
| 2 | Tope que solo cuenta lo cobrado, y detector de copias que aprenden al examinarse | No cae donde caía el original; misma nota en 5 mundos | `04/examinador2.py` |
| 3 | Resumen para 24 vidas | De romperse con 12 a funcionar; ahorro falso del 8 % eliminado | `04/resumen2.py` |
| 4 | 24 vidas sin biblioteca en vez de 12 | El paso 1 pasa del 55 al 75 % en el caso difícil (simulación) | `02/potencia2.py` |
| 5 | Falsas alarmas: nunca más de 12 | Aprobar con un 10 % de falsas: de 53 a 0 % (simulación). Precio: una máquina con un 2 % de falsas aprueba menos, 41 % en vez de 56 % | `02/potencia2.py` |
| 6 | Mundos «cerca» sin repetir | 8 parejas repetidas de 96 → 0 | `04/mundos_corregido.py` |
| 7 | Memoria de leyes que aguanta ruido | Tareas mal: de 15, 85 y 99 % a 0, 0 y 0,1 % | `05/memoria_ruido.py` |
| 8 | Alarma para excepciones raras | 25 → 46 de 500, sin falsas alarmas. Solo sirve sin ruido | `01/alarma_rara.py` |
| 9 | Aviso de cambio que descuenta la inseguridad de la ley | Falsas de 29 a 13 y de 41 a 6; mismas 940 detecciones | `08/alarma_con_palanca.py` |
| 10 | Cobrar por el número de fórmulas probadas (EBIC) | Aciertos de 89,2 a 95,0 %, y de 73 a 80 de 80 | `08/phi150_corregido.py` y `09/ley_con_menos_terminos_de_mas.py` |
| 11 | Comprobar la ley fuera del rango visto | Detecta la ley mala: de 0–1,6 a 93,5–100 %. `tanh(2x)` se escapa | `09/salir_del_rango.py` |
| 12 | H115 que ve ramas ocultas | De 0 a 54 de 54. Sin ramas gasta un 73 % más | `13/c_profundo.py` |
| 13 | Agente que olvida (H110) | Preguntas tras un cambio: 623 → 463. Entre un 6 y un 8 % peor si nada cambia | `13/b_olvida.py` |
| 14 | Memoria que guarda solo lo que no sabía componer | +16,4 puntos en transferencia y novedad. Baja en lo nuevo, en adquisición y en retención; contándolo todo son unos 13 | `14/piezas.py` |
| 15 | Núcleo común 1.1 | Selector −7,7 %, documentos −7,9 %. Empata con la regla sencilla. En votos es peor | `24/nucleo11.py` |
| 16 | Lanzador que conserva el entorno | Pasan sus 7 pruebas; ninguna mira este fallo | `22/launch_control_corregido.py` |
| 17 | Juez final con «contiene la respuesta» | E frente a completo: 943 → 1.302 aciertos | `22/final_frontier_corregido.py` |
| 18 | Campaña que se reanuda tras un fallo, y aviso frente al original | De bloquearse a terminar (cola falsa) | `28/corregidos/` |
| 19 | Reparto de bits en unidades comunes | KL un 26–31 % menor en tres de cuatro tamaños de un modelo mini. La pérdida real no mejora | `28/corregidos/run_model.py` |
| 20 | Quitar la escala de 16 bits por grupo | A igual tamaño, un 11–13 % menos de error por matriz. Falta la KL | `34/escala_corta.py` |
| 21 | Certificado de precisión ajustado | 3,205 → 2,60 bits, 0 decisiones cambiadas. Una regla sin garantía gasta 1,96 | `37/cert37b.py` |
| 22 | Cota de redondeo conjunta (LX) | 85,3 → 81,5 lecturas, máximo de 100 a 93. Falta revisión externa | `19/cota_conjunta.py` |
| 23 | Control de recursos que no se atasca | 0 → 1 de 1 reservas liberadas | `38/resource_gate_corregido.py` |
| 24 | Ruta única para ejecutar el códec | Vuelve a arrancar | `32/prepara.sh` |

**Mejora con una sola mirada:** calibrar `selector_contexto` por banco baja los fallos en HotpotQA de 10,2 a 4,6 % con garantía del 5 %, a cambio de 3 puntos más de contexto (`07/repartos.py`).

**Textos corregidos que se pueden usar:** `25/DEMOSTRACION_corregida.md`, `27/Teorema_Interacciones_General_corregido.md`, `16/MATRIZ_INTERACCIONES.*`, `28/corregidos/AUDIT.md`, `31/TEXTO_PROPUESTO.md` y `09/INDICE_PHI_al_dia.csv`.

**Copias corregidas que NO se pueden usar tal cual:**
- `15/IAG_TODO_LO_UTIL_corregido.md`: líneas 38, 50, 87, 88 y 134. Su inventario: 85 y 86. Los valores buenos están en `CONTRADICCIONES.md`, apartado B.
- `38/VEREDICTO_HANDOFF_corregido.md` y `26/TEXTO_59_PROPUESTO.md`.
- `14/Teorema_…_corregido.md`: vale la copia de la 27.
- `47/inventario_corregido.py`: todavía abre tres tipos de archivo de claves.

## 4. En qué orden y quién decide

| Orden | Qué | Quién decide |
|---|---|---|
| 1 | Liberar disco. Candidatos: 9 ZIP antiguos de guiones (1,88 GB; que no contienen nada exclusivo lo comprobó una sola parte) y dos instaladores (0,9 GB) | **La persona:** es un borrado |
| 2 | No enseñar el protocolo del piloto a un cliente sin la tabla real, y medir antes la detección del revisor | **La persona:** es un compromiso con clientes |
| 3 | PHI CORE, antes de congelar: probar el arreglo 1 con los lenguajes de verdad, elegir el largo de los episodios y rehacer las huellas | Quien construye PHI CORE lo mide. Congelar lo decide **la persona** |
| 4 | Automejora, antes de otra tanda: mejoras 2, 3 y 6, y los controles que faltan. La 6 cambia los mundos y no se mezcla con v4 | Quien construye la máquina |
| 5 | Automejora: mejoras 4 y 5. `REGLAS.md` está congelado, así que irían en una enmienda firmada antes de congelar los mundos | **La persona** |
| 6 | Rehacer la copia de la 15 con las líneas señaladas y después actualizar `IAG_TODO_LO_UTIL.md`, `INVENTARIO_MATEMATICAS.md`, `phi/INFORME.md` y la matriz | Prepararlo, cualquiera. Sustituir los originales, **la persona** |
| 7 | Notas de corrección en trabajos congelados (`agente_conjunto`, `exl3_05B`, `wl28_salida`, `precision_certificada`): añadir una nota aparte, sin tocar lo sellado | **La persona** |
| 8 | Una carpeta única con el códec y sus huellas, usando `32/prepara.sh` | Cualquiera, en una carpeta nueva |
| 9 | Códec: medir en KL los 64 estados sin escala por grupo, con textos nuevos. Lo esperable es empatar con EXL3 | **La persona:** gasta GPU y un examen nuevo |
| 10 | Campaña de CODEX: no reanudarla sin las mejoras 16, 17 y 18. Con el prompt real no cumple su propia meta | **La persona** |

OneDrive y la web no se han mirado y no se propone ningún cambio en ellos. Cualquiera que surja lo decide la persona.

## 5. Las diez cosas que más ayudan a PHI CORE

El orden es mi criterio. Salvo la primera, son hipótesis para PHI CORE: están medidas fuera de él, casi siempre en simulación.

1. **No fiarse de un lenguaje solo porque dé buenas probabilidades.** Exigir también que prediga mejor que no saber nada, y tres episodios de comprobación. Mejora 1.
2. **Un «no lo sé» con garantía.** El certificado de `leyes_nuevas` dio 0 falsas alarmas en 810. Hoy el núcleo decide con una regla sin límite de error demostrado. Hay que medir «conocido» y «ajeno» con la misma vara.
3. **Separar tres respuestas:** «no hay ley», «es esta ley» y «algo falla y no sé qué». La última hace falta: el certificado no detectó ninguna de las 270 leyes que ningún lenguaje suyo podía escribir.
4. **Comprobar donde no se ha mirado:** fuera del rango visto (mejora 11), a otra profundidad (12) y con unas pocas lecturas al azar. En H98, 16 lecturas bajaron los programas falsos de 309 a 1 de 491.
5. **Empezar explorando con una lista fija y amplia,** y tenerla de rival. Elegir por desacuerdo solo ganó con ruido en la medida.
6. **Cobrar por cuántas leyes se han probado.** Mejora 10.
7. **Avisar de cambios descontando lo insegura que es la ley.** Mejora 9. `lenguajes/continuo.py` ya usa esa inseguridad al predecir, pero no al buscar qué ha cambiado (leído).
8. **Reutilizar una ley guardada solo tras una prueba con error acotado.** Mejora 7. Exige preguntas nuevas al azar y saber qué contestaría el mundo si la ley fuera falsa.
9. **Memoria que se gana el sitio:** guardar lo que no se sabía componer (14), cobrar lo que ocupa y poder olvidar (13). Siempre con la búsqueda base conservada, porque la memoria empeora lo nuevo.
10. **Un examen que nadie pueda discutir.** Guardarlo donde el constructor no lo lea, publicar su huella antes, correr el mundo en otro proceso y añadir familias que ningún lenguaje pueda escribir. `CRITERIO.md` está sellado: esto último, para el examen siguiente.

**No ayuda:** el códec, WL28, los selectores de documentos, la fórmula de ventanas, los ahorros de lecturas y las tablas exactas de circuitos (ahorran un 1,5 % con 4 bits). Pueden valer por sí mismos, pero no enseñan a descubrir leyes.

## 6. Lo que no se sabe

- **Si PHI CORE pasa su examen.** Nadie lo ha abierto.
- Sin auditar en `phi_core`: `planifica.py`, los lenguajes, los candidatos y las notas de `teoria/`.
- De la parte 07 (`phi/memoria_economia`), siete programas sin repetir y tres cortados por tiempo. No existen carpetas 39 a 46 y no consta que faltara encargarlas.
- `selector_contexto` (respuestas generadas, frases y MuSiQue), `mercado_revision`, `refutar_inter`, `refutar_wl`, `local_pilot` y `history_sources`.
- Las versiones de Interacciones recién encontradas (X a XX, XXIII, XXIV, LI, LVIII y LIX).
- Los fallos leves se comprobaron solo por muestreo.
- Ninguna mejora del códec de las partes 31 a 36 está medida en perplejidad o KL. Nada lo ha repetido alguien de fuera.
- Varias partes solaparon procesos o pasaron de 40 segundos y lo dejaron escrito.

**Lo que he hecho yo.** He leído los 39 informes, `CONTRADICCIONES.md`, `HUECOS.md` y los resultados de las siete comprobaciones, algunas solo por el resumen que entregaron. He ejecutado cuatro cosas:
- La tabla de v4 con seis vidas. Con cinco me salen las mismas cifras que a la comprobación 1.
- La prueba del lenguaje tramposo, con y sin el arreglo `fia`: `python -W ignore -I -B phi_core/pruebas/revision_nucleo.py mentirosa`, con `ARREGLO=fia` delante para la segunda.
- La cuenta exacta del certificado del piloto.
- Las huellas de `phi_core`.

Los dos programas propios están en `/private/tmp/claude-501/s/366774785156/scratchpad/total/`, una carpeta temporal que puede borrarse.
