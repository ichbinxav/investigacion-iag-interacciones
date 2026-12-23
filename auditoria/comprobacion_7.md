# Comprobación 7: auditorías 37, 38, 47 y 48

23-12-2026. He intentado tumbar cada fallo grave o medio y cada mejora. No he tocado nada existente. Lo leve, solo por muestreo. «Ejecutado» es repetido hoy por mí; el resto está marcado como leído.

## En resumen

- **Las cifras de los cuatro auditores salen casi todas iguales.** Lo que falla son lecturas: cosas «que nadie recogió» y sí estaban recogidas.
- **37 aguanta.** El certificado baja de 3,205 a unos 2,60 bits. Lo he repetido con otro sorteo y con un programa mío.
- **38: ningún fallo queda como grave.** Los dos «graves» ya estaban en `AUDITORIA_WEIGHTLAB.md`. Y las seis políticas «sin medir» sí se midieron el 22-dic en 350-400 preguntas: pierden entre 8 y 10 aciertos más, aparte de wiki:7766. Descartarlas está bien fundado.
- **47: se cae su hallazgo de disco.** La lista de borrado existe, en `agentes/ESTADO_resto.md:425-442`.
- **48: dos fallos cambian.** Las tres huellas que «no coinciden» se recuperan deshaciendo la corrección anotada. El dato «no recuperable» se recupera en 1,4 segundos.
- **Nuevo, y desfavorable para `leyes_nuevas`:** su control sin certificado no daba falsas alarmas porque medía con dos varas. Con una sola vara da 26 de 810.

## 37: precision_certificada y AUDITORIA_WEIGHTLAB.md

| Medida (ejecutado) | Auditor | Yo |
|---|---:|---:|
| Certificado B original, 100 estados | 3,205 | 3,205 |
| Cota ajustada, mismos 100 | 2,720 | 2,720 |
| 3 celdas, 3.000 estados, otra semilla (99) | 2,607 | 2,602 [2,578; 2,627] |
| 4 celdas, 3.000 estados | 2,550 | 2,552 |
| 3 celdas, **programa mío**, 100 estados al azar, dos veces | no hay | 2,642 y 2,599 |
| Regla de tres valores, 256 repasos, 3.000 estados | 1,96; 3.000 aciertos | igual |
| La misma con 64 repasos | 1,94; 2.999 | igual |
| Elegir al azar según probabilidades, 300 estados | 2,536; 300 iguales | igual (mismo sorteo) |

Ninguna decisión cambiada en ninguna fila certificada. La demostración (varianza p²/12, V+1 sucesos) la he leído y es correcta. La elección de 3 celdas quedó anotada antes del examen y la huella del programa cuadra.

**Confirmados**
- **A gasta más que leer el archivo exacto:** 4,952 frente a 6,304 bits (+27 %).
- **19.5:** el error real con 2.048 predicciones es del 10,7 al 16,9 %, no ±6,2 %. La sección sigue sin nota.
- **70 notas debajo de frases que siguen escritas.** Las del título 4 y de la línea 1067 van justo debajo. La tabla de 22.1 tiene además un aviso delante. Es un riesgo al citar, no un error oculto: lo bajo a leve.
- **166 de 166 cifras** cuadran.

**Matices**
- «El rival era flojo» es una mejora, no un error de RESULTADO.md: ya decía que la regla sencilla es más barata. Lo bajo a leve.
- El 64 % compara 100 estados con 3.000. Con el certificado mejorado, en los mismos 3.000 estados, la diferencia es del 33 %.
- 1,96 y 2,60 suponen empaquetar tres valores en 1,585 bits. Cinco valores en un byte dan 1,6, casi igual. No está programado.

## 38: entrega de Codex

**Los números se repiten todos:** 8.124 recuentos, 58,745 / 59,119 / 58,659 %, 6 de 21 políticas por encima del 60 %, 19 de 19 en wiki:7766, 116 de 3.205, 0 de 270 y 38 % cortadas.

**Cambian de gravedad**
- **Ahorro del 60 % (de grave a media).** `INFORME_ESTADO.md:43` lo da como recuento de contexto y avisa de que no es ahorro neto. El HANDOFF e `INFORME_LOCAL.md` ya publican el 59,119 % real de E. La doble cuenta ya estaba en `AUDITORIA_WEIGHTLAB.md:540`. Lo nuevo es tener las 21 políticas en las 3.205 preguntas.
- **Descarte por una pregunta (de grave a leve).** Cierto para lo guardado en CODEX, y ya dicho en `AUDITORIA_WEIGHTLAB.md:519`. Pero no es «la única prueba en contra»: están las medidas de la sección 53, en `politicas_contexto/resultados/`. Cruzadas con el contexto completo, por coincidencia exacta:

| Política | Preguntas | Pierde sin contar wiki:7766 | Gana |
|---|---:|---:|---:|
| bm25_docs | 400 | 8 | 19 |
| I | 350 | 9 | 14 |
| D | 400 | 10 | 11 |
| F | 350 | 9 | 11 |
| C | 400 | 10 | 14 |
| J | 350 | 9 | 10 |

**Confirmados**
- **AWQ:** 11,83 bits, 7,42 sin la copia. He sumado las dos tablas del archivo y son idénticas. Ya estaba en la sección 14.
- **Falta BF16 (17,06)** en HANDOFF e `INFORME_LOCAL.md` (leído). AWQ +20,3 % y WL22 +354 % (ejecutado). La sección 14 ya daba el +20,3 %.
- **Umbral de parada saltado:** 1,52 y 5,82 frente a 1,5. `barrido.py` comenta que el piloto fue malo y se conserva como resultado negativo, pero no justifica seguir.
- **`resource_gate.py`:** reproducido, y la corrección funciona. Pasan las 8 pruebas originales.

**Mejoras:** aguantan el ahorro exacto, los tamaños e intervalos y el control de recursos. La segunda métrica no es nueva: la sección 23.1 ya daba 968 frente a 1.334 con otra normalización. **El veredicto corregido no debe usarse tal cual:** dice que las seis políticas solo se probaron en 8 preguntas.

## 47: agentes/codex_* y HUECOS

- **515 y 931 sin fuente: confirmado** en `agentes/`. No he abierto las bases de datos de `~/.codex`; el origen podría estar ahí.
- **Fotogramas: descartado.** Son de un vídeo de CAMBRA, fuera del encargo. Lo mismo las fotos de CAMBRA y el censo de OneDrive.
- **«Nadie consolidó los borrados»: falso.** `ESTADO_resto.md:280` y su tabla de la línea 434 recogen los 9 ZIP (1,88 GB) y seis partidas más, unos 3,1 GB. Los tamaños sí son exactos.
- **«Un test usado para elegir deja de ser test»: falta la frase, no la regla.** `phi_core/CRITERIO.md:5` y `:24` ya exigen una sola pasada, semillas sin usar y otro examen si falla. Lo de los modelos emparentados sí falta. Queda en leve.
- **Registros de sesiones:** 267 archivos y 489.788.746 bytes, confirmado. Que lo anterior sea irrecuperable no está probado: solo se sabe que no está en esas dos carpetas. Leve.
- **Inventario corregido: mejora a medias.** La memoria baja de 195 a 17 MiB. Pero en mi prueba siguió abriendo `credentials.json`, `id_ed25519` y `cert.p12`. No usarlo donde haya claves.

## 48: resto de agentes

- **Fuente de las conversaciones desaparecida: confirmado** en la ruta citada. Tampoco está en las otras carpetas temporales de esa zona.
- **Huellas: refutado en lo importante.** Quitando el recuadro añadido en `contradicciones` y `antecedentes_codec`, y cambiando «355 leyes (corregido: antes ponía 405)» por «405 leyes», salen las tres huellas firmadas. El aviso de `leyes_nuevas` sí existe, en su línea 12. Queda leve: `REVISIONES.sha256` no se comprueba con `shasum -c`.
- **Copia previa distinta de la auditada: confirmado.** 3.193 líneas frente a 3.144. Una cita de 75 no aparece.
- **Dato «no recuperable»: falso.** Los mundos salen de su semilla. Repetí solo el ajuste del catálogo: 1,4 segundos, y el acierto guardado coincide en 270 de 270. En los mundos sin ley contestó «no hay ley» en **270 de 270**; en los que tienen ley, dio una ley en 270 de 270. Es una buena noticia para el método.
- **Dos varas en el control: confirmado, y pesa más de lo dicho.** El auditor afirma que el sesgo es conservador. En la clase «oculta», la longitud estricta fue menor que la otra en 52 de 165 mundos. Repetí los 1.620 mundos:

| Mismas clases, sin certificado | Falsas alarmas (810) | Dice «oculta» (810) |
|---|---:|---:|
| Como está programado, dos varas | 0 | 806 |
| Todo con longitudes estrictas | **26** (3,2 %, todas con ruido sesgado) | 807 |
| Certificado (registro original) | 0 | 781 |

Así, «el certificado no mejoró lo medido» depende de esa mezcla. El código estricto del catálogo lo he escrito yo y hay otros posibles; el 26 puede cambiar con otro.

**Mejoras:** `verifica_citas.py` da 74 de 75 (antes, 1). `HUELLAS_HOY.sha256` da 10 de 10, pero solo firma lo que hay hoy: no prueba que coincida con lo revisado.

## Lo que ayuda a PHI CORE

1. **Usar la misma vara al comparar «conocido» con «ajeno».** Mezclarlas escondió 26 falsas alarmas.
2. **El certificado de `leyes_nuevas`** sale reforzado: 0 falsas alarmas a cambio de 26 detecciones menos.
3. **Separar «no hay ley» de «ley conocida»** ya funciona por dentro. Solo falta decirlo en la salida.

## Lo que no he mirado

- **Leves comprobados:** redondeo a 16 bits, corrección por comparaciones de la sección 61, `Avance_verificado`, la lista de aprobados de `Conjunto`, AWQ frente a GPTQ, 127 carpetas, credenciales del inventario y la ausencia de los veredictos de `conv_ciencia`. Se sostienen. El resto, sin comprobar.
- No he repetido las cuentas de `maquinas_estados` ni `antecedentes_teoremas`, la comparación por huella de los guiones, ni las huellas del cierre.
- La mejora en los 300 estados nuevos (3,154 a 2,715) solo la he leído.
- Todo lo del certificado son bits leídos, no tiempo ni energía, en una capa de un modelo.
- No he abierto `phi_core/universos`, OneDrive, credenciales ni conversaciones.

Para repetir las medidas propias: `propio.py`, `amp.py`, `lc.py`, `sinley.py` y `h.py`, en `/private/tmp/claude-501/s/366774785156/scratchpad/comp7/` (carpeta temporal, se puede borrar sola).
