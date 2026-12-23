# Todo lo útil para la IAG

> **Copia corregida por la auditoría 15 (23-12-2026).** El original no se ha tocado. Los cambios están en `corrige.py`.

23 de diciembre de 2026. Reúne Cognition Zero, IAG‑Q y PHI, Interacciones, WeightLab y las conversaciones con ChatGPT y Codex.

## En corto

- **No tenemos una IAG ni una prueba de que vayamos camino de una.** Casi todo está medido en mundos artificiales pequeños, con reglas que alguien escribió antes.
- **Sí tenemos piezas útiles para un agente que aprende con pocas preguntas y sabe cuándo no fiarse.** Las mejores tratan de comprobar, no de buscar más deprisa.
- **La memoria ayuda en unos casos y estorba en otros.** Ayuda si es barato volver a comprobarla y si el agente reconoce en qué situación está.
- **El hueco principal es crear ideas nuevas.** Cuando la explicación correcta no está en su catálogo, el sistema suele dar por buena una falsa o no enterarse.
- **Varios ahorros publicados dependían de un rival flojo.** Aquí van las cifras frente a rivales fuertes.

## Cómo leerlo

| Etiqueta | Significa |
|---|---|
| **Demostrado** | Hay una prueba matemática revisada. Vale solo con sus condiciones |
| **Medido** | Lo hemos ejecutado o repetido. Si no digo otra cosa, en mundos artificiales |
| **Dicho** | Aparece en las conversaciones; nadie lo ha medido |
| **Idea** | Sin construir |

«Refutado» quiere decir que otro agente intentó tumbarlo. **(R)** marca lo que pasó por ese intento y aguantó o quedó corregido. Lo demás no ha tenido una segunda revisión.

---

## 1. Las piezas que me quedaría

### Comprobar antes de creer

| Pieza | Resultado | Condición o límite |
|---|---|---|
| **Que solo quede una explicación no prueba que sea cierta** | Medido. Si la verdad está fuera del catálogo, H98 entrega un programa falso el 65,9 % de las veces; dentro, 0 de 315 | Es el fallo más importante de todo Cognition Zero |
| **Comprobaciones al azar antes de aceptar (R)** | Demostrado y medido. Para cazar un error que afecte a una fracción p de los casos hacen falta unas 3/p comprobaciones | Las «16 comprobaciones» de H98 bajaban los falsos al 2,6 %, pero solo bastan si el programa falla en al menos un 17 % de los casos |
| **La memoria propone y otra prueba acepta** (H82) | Medido. Ahorra un 19,5 % de consultas sin errores, si la regla real está en la clase pequeña; fuera de ella cuesta igual o hasta un 4 % más. Fiarse de la memoria sin más aprueba reglas falsas el 41–49 % de las veces si la real es ajena | La regla debe estar en la clase amplia. No incluye el aprendizaje previo, que tarda 16 operaciones en pagarse |
| **Certificado para toda longitud** (H116) **(R)** | Demostrado. Otro programa puede comprobar lo aprendido | Exige saber el número máximo de estados. Si ese máximo es falso, se escapa el 26 % de los errores probados |
| **Abstenerse** (H115) | Medido. De 20 mundos con una rama escondida, se abstuvo en 16 | En 2 entregó un modelo con fallos sin avisar |
| **Quien construye no certifica** | Dicho, y confirmado hoy: el refutador tumbó 3 de 12 conclusiones de los propios agentes | Dos IA pueden equivocarse igual |

### Preguntar mejor

| Pieza | Resultado | Condición o límite |
|---|---|---|
| **Elegir entre lo que ya hay que mirar (R)** (H140) | Medido en las mismas 200 redes: 179 unidades por red, frente a 193 leyendo en orden y 236 del método publicado | Solo con las leyes dentro del catálogo. Si no lo están, estos métodos aceptan una ley falsa entre el 9 y el 100 % de las veces, según la ley (medido leyendo en orden y con el método publicado) |
| **Leer solo donde las explicaciones discrepan** | Medido. Un 83 % menos que leerlo todo, sin experimentos previos. El método publicado, con la misma vara, ahorra un 79,6 % | Los dos porcentajes dependen del largo del panel. Frente al método publicado es un 18 % menos |
| **Aprender una regla entera solo si se va a usar mucho (R)** (H80) | Medido. Con 8 tareas o menos sale mejor preguntar solo lo pedido (−12 % a −68 %); con 16 empatan; con 40 compensa aprenderla entera | El cruce depende de cada problema |
| **Descubrir qué afecta a qué** (H90) | Demostrado el mínimo posible **(R)**; medido, gasta entre un 0,7 y un 11 % más | Si una acción tiene una excepción que depende de dos cosas más, falla en silencio el 68,5 % de las veces, y el 22,6 % con 16 pruebas al azar ([auditoría 11](../11/INFORME.md)). El «no falló ninguno» de antes contaba cuatro acciones defectuosas por mundo y bastaba cazar una. Para bajar del 5 % con esa excepción (1 de cada 16 estados) hacen falta 47 pruebas |
| **Probar muchos casos en un solo ensayo** (H115) | Medido. Encuentra 16 de 16 palabras secretas; de una en una, 0 de 40 | Se le daban la longitud y la instrucción |
| **Aprovechar primero lo ya pagado** (H120) | Medido. Ahorra un 7,2 % sin memoria; con memoria, un 4,8 % | Ahorra evaluaciones, no tiempo: calcularlo todo era mucho más rápido |

### Recordar y reutilizar

| Pieza | Resultado | Condición o límite |
|---|---|---|
| **Acumular lo aprendido sobre un buen método base (R)** (H99) | Medido. Ahorra un 36 % frente al mejor método sin memoria | Solo si comprobar «¿es esta la máquina?» cuesta 2 preguntas o más. Si cuesta 1, empata; si es gratis, pierde por mucho |
| **Guardar el camino, no solo la respuesta** (H65) | Medido. Entre un 21 y un 29 % menos de operaciones que el mejor índice fijo, en 120 de 120 mundos | Con 8 y 9 elementos gana un método clásico que conoce la estructura. Las rutas salen más largas: la ventaja se pierde si cada solución se ejecuta entre 3 y 11 veces |
| **Memoria con salida de emergencia** (H110) | Medido en 50 tareas. 321 consultas si el mundo se repite, 618 si cambia y 1.350 si es al azar; sin memoria son siempre 1.350 | Con estructuras mezcladas, la memoria sin salida gastaba menos (483 frente a 574). Un conteo equivocado en 1 da un fallo sin aviso el 12 % de las veces (R) |
| **Reutilizar un plan viejo (R)** (H74) | Medido. Se reutiliza entre el 80 y el 100 % **si el agente sabe dónde está**, aunque no siempre es el plan más corto | Sin eso, con planes de 6 pasos o más reutiliza alrededor del 1 % |
| **Practicar antes o deducir sobre la marcha (R)** (H81) | Medido. Practicar gana si no se sabe cuántas piezas comunes hay; deducir gana si se sabe exactamente | El 68,6 % publicado no contaba la práctica; contándola es un 17–18 % |

**Demostrado, y útil para planificar por partes** (H91–H97): se puede completar un primer paso P hasta la meta T solo si P nunca junta dos casos que T necesita separar. Así se descartan comienzos sin probar los finales.

### Notar que falta algo

Es la pieza más cercana a «descubrir», y también la más verde ([informe](../../agentes/leyes_nuevas/INFORME.md)). Un revisor recontó las cifras con programa propio y coinciden.

- **Medido, a favor:** propuso una variable oculta en 781 de 810 mundos que la tenían, sin ninguna falsa alarma en otros 810. Es un examen favorable: las ocultas salían de la misma familia que el sistema sabe proponer. En 270 mundos con una mezcla sin memoria, afirmó memoria en falso en 4.
- **Medido, en contra:** en 540 mundos con leyes que sus piezas no podían escribir, **no detectó ninguno**.
- **Lección:** hay que separar «algo falla y no sé qué» de «propongo esta explicación». Lo primero no debe depender de lo que el sistema ya sabe imaginar.

---

## 2. Lo que no hay que repetir

| Idea | Qué pasó |
|---|---|
| Que el sistema elija método por recompensa (H66) | 0,03 % peor que elegir uno fijo. Arreglar el método valió unas 90 veces más |
| Preguntar por efectos en vez de directamente (H130) | Empeora un poco |
| Memoria de lecciones entre tareas (H116) | 11 de 21 con ella y 11 de 21 sin ella, más el coste de aprenderlas |
| Agente con memoria frente a búsqueda sencilla (COGNITION_01) | 36,0 % frente a 96,4 % de una búsqueda por los dos lados, sin memoria. Vale cuando las operaciones se pueden deshacer |
| Vocabulario inventado para llegar más lejos (H97) | En tareas parecidas empata con esa búsqueda (99,8 y 100 %); en tareas distintas resuelve menos (76 frente a 100 %). A favor: responde unas 6 veces más rápido |
| Resumir el mundo en clases exactas (H71) | Un solo cambio puede deshacer todo el resumen, y necesita muchas consultas para compensar |
| Certificado compacto de máquinas de estados | Gasta un 9 % más que lo mejor ya conocido. **Usar TTT + Wp** ([informe](../../agentes/maquinas_estados/INFORME.md)) |
| Inventar operaciones siempre (PHI‑11 y 68) | Según el chat, acortan los programas un 34 % y encarecen encontrarlos un 104 %; en una familia nueva, un 142 % más de coste |
| Presentar el 92,69 % de Interacciones como ahorro frente a otros métodos | Es frente a leer las 820.864 posiciones **una a una**. Frente al mejor plan fijo es un 3,74 % (59.975 y 62.305), con lecturas de grupo simuladas |
| Presentar los circuitos de PHI‑95 como ahorro (812 a 579) | Un Gauss de Jordan que prueba los seis órdenes de columnas también da 579: ahorro cero (el de dos pasadas da 585). Solo con 3 bits: con 4 y 5 la tabla exacta ahorra un 2,4 y un 6,3 % ([auditoría 06](../06/INFORME.md)) |
| Presentar 435 frente a 3.020 preguntas (PHI‑124) | Frente a cinco preguntas fijas bien elegidas son 435 y 500: un 13 % |
| Medir por aciertos (H115) | Un modelo que ignora los controladores ocultos acierta entre el 62 y el 79 % |
| Velocidad de H118 V2 | Ganaba 20 de 21 en su equipo y 7 de 21 en este Mac |

---

## 3. Matemáticas que se pueden usar

| Resultado | Estado | ¿Es nuestro? |
|---|---|---|
| Con f lecturas falsas como máximo, basta con C(f+1) + f rondas | Demostrado | En parte. La cota inferior y el caso de un canal ya existían. No he encontrado antecedente para grupos que se solapan |
| Si no hay «estrella completa», se ahorra al menos una consulta (con f ≥ 1 y leyendo los canales de uno en uno) | Demostrado | Sin antecedente encontrado, que no es lo mismo que nuevo |
| Hasta 5 canales basta con redondear una fracción; con 6 falla en 95 de 16.143 tipos | Demostrado con ordenador | Hasta 5, no: se deduce de un artículo del 1-12-2026. La tabla de 6 no la encontré publicada |
| Dos estímulos fijos identifican cualquiera de las 2.632 leyes de H140 **(R)** | Demostrado | Sin comprobar |
| 27 preguntas recuperan cualquier fila de 64 columnas **(R)** | Demostrado | Es una construcción clásica |
| Vigilar ventanas seguidas: cuánto se lee de más en el peor caso, y que ningún algoritmo determinista exacto lo mejora | Demostrado ([prueba](../../ventanas/DEMOSTRACION.md)) | Sin antecedente encontrado. El caso de una sola ventana ya se conocía |
| Encontrar una respuesta cuesta más que comprobarla, y ese sobrecoste baja al menos como 1/(f+1) con f lecturas falsas | Demostrado para problemas finitos ([prueba](../../nucleo_comun/investigacion/ventanas_certificado/INFORME.md)) | Tiene antecedentes directos. Que sea una constante exacta entre f+1 no vale siempre |
| Coste exacto si cada canal tiene un precio distinto (preguntas de un canal, con estrella completa) | Demostrado ([teorema 3](../../agentes/demostraciones/INFORME.md)) | Sin comprobar |

Para qué sirven: decir **cuántas lecturas hacen falta** cuando un sensor, una herramienta o un modelo puede mentir unas pocas veces. No sirven si falla siempre igual.

Detalle: [demostraciones](../../agentes/demostraciones/INFORME.md), [redondeo](../../agentes/redondeo/INFORME.md) y [antecedentes](../../agentes/antecedentes_teoremas/INFORME.md).

---

## 4. Lo que aportan las otras líneas

**Interacciones: leer menos** ([informe](../../agentes/coste_total/INFORME.md))
- Medido con preguntas reales y un modelo pequeño: cuesta un 54 % menos que enviar todo el texto sin caché y la respuesta contiene la solución más veces (1.334 frente a 966 de 3.205). Con coincidencia exacta no hay mejora demostrada.
- **No cumplió su propio criterio.** Un buscador clásico (BM25 con dos documentos) es más barato: el nuestro cuesta un 40 % más, aunque contiene la solución 6,3 puntos más veces.
- Casi todo el mérito es de un filtro sencillo de documentos. Con 4 o más preguntas sobre el mismo texto, reutilizar la caché sale más barato según el cálculo; no se ha medido con qué calidad.
- Tener toda la evidencia delante no garantiza la respuesta: así ocurrió en 139 de los 141 aciertos perdidos.

**Revisión humana** ([informe](../../agentes/piloto_revision/INFORME.md))
- Medido: las personas fallan en los mismos casos que el sistema. Una sola persona ve el 74 % de sus errores reales; si además tiene que estar de acuerdo un árbitro, el 58 %. Los errores inventados los ven casi todos (99 %). **Hay que probar al revisor con errores reales.**
- El certificado de «quedan como mucho tantos errores» cumplió lo prometido, pero no siempre se consigue.

**WeightLab: un modelo más pequeño en casa**
- La salida WL28 del modelo de 7B ocupa 337 MB, frente a 375 de Q5_K, y se desvía la mitad en los seis idiomas con los que se calibró. En otros idiomas y código se desvía un 23 % más. El ahorro es un 0,8 % del modelo entero. No se ha demostrado que sea más rápida.
- Frente a EXL3 no ganamos.
- Comprimir sirve para que quepa el modelo, no para que razone mejor. Estos 37 MB apenas cambian si cabe.

**IAG‑Q y PHI: inventar y comprobar leyes** ([informe](../../phi/INFORME.md), [lo que falta](../../PHI_RECOVERY/INFORME_DE_LO_QUE_FALTA.md))

Los 23 programas de IAG‑Q existen y funcionan. De PHI no ha aparecido ningún programa original: hay cifras, fórmulas y reconstrucciones nuestras. Lo que se queda:

- **Memoria de leyes con comprobación aparte (Q22).** Medido, sin ruido: un 60 % menos de preguntas si se repite el 90 % de las tareas y un 27 % menos si se repite la mitad. Deja de compensar por debajo del 20–25 %. **Con un 1 % de respuestas equivocadas falla el 17 % de las tareas**; hay una versión corregida que aguanta ([auditoría 05](../05/INFORME.md)).
- **Preguntas nuevas antes de fiarse.** Medido, sin ruido: sin comprobar se acepta una ley falsa 87–91 veces de 100; con 5 preguntas nuevas, menos de 1 de cada 500. Eso vale si la ley falsa falla en el 60 % de los casos o más; si casi acierta, se cuela mucho más. Con ruido no basta.
- **Reparar en vez de reaprender.** Demostrado: si en una ley lineal de 64 coeficientes cambia como mucho uno, bastan 7 preguntas, y menos es imposible. Con las mismas 7 bien elegidas se detecta siempre que han cambiado dos. Las otras 5 que se usaban solo protegen de tres cambios o más. Solo sin ruido.
- **Dos cálculos baratos como certificado.** Demostrado: si una solución rápida coincide con un límite inferior, es óptima. Al crecer el problema casi nunca coinciden.
- **Elegir el experimento donde más discrepan las leyes, en un rango amplio.** Medido: con 100 veces más ruido acierta la ley el 92 % tras dos experimentos, frente al 59 % al azar. Casi sin ruido da igual.

**Conversaciones con ChatGPT y Codex** ([detalle, apartado 4](../../agentes/ESTADO_CONVERSACIONES.md))
- Más llamadas no dan más resultado: 253 llamadas en un día para una sola pieza publicada.
- Hecho significa comprobante **releído**. Hacen falta tres estados: hecho, no hecho y **desconocido**.
- La memoria debe llevar fecha, origen, caducidad, a qué sustituye y cuánta certeza tiene.
- Hay que cerrar el ciclo: señal, decisión, acción y **resultado**. Sin el resultado no se aprende.
- El gasto se reserva antes de cada llamada.

---

## 5. Cómo lo juntaría (construido en pequeño y examinado)

1. **Proponer.** La memoria y un modelo local sugieren explicaciones y planes.
2. **Mirar donde discrepan.** Elegir entre lo que ya hay que leer antes de pagar experimentos.
3. **Tener salida.** Si la memoria falla, usar un método general que no dependa de ella.
4. **Comprobar aparte.** Lecturas al azar, tantas como exija el error que se tolera.
5. **Guardar con condiciones.** Qué se supone, hasta dónde vale, cuándo caduca y qué lo tumbaría.
6. **Vigilar en uso.** Una alarma que pueda decir «algo falla y no sé qué» y devuelva el problema al paso 1.

Es lo mismo que pide «PHI CORE»: una sola máquina en vez de experimentos sueltos. Ya está en construcción en [phi_core](../../phi_core/CONTRATO.md), con el [criterio](../../phi_core/CRITERIO.md) congelado y sin pasar el examen. [El agente conjunto](../../agente_conjunto/CONTRATO.md) lleva los pasos 1 a 4 y la alarma del 6. No tiene un modelo que sugiera, ni caducidad de lo guardado, ni cambia su propia forma de aprender.

### La primera prueba
**Estado:** agente, rivales y examen construidos y congelados con huellas. **Pasó los tres criterios** ([resultado](../../agente_conjunto/RESULTADO.md)): avisó en los 300 mundos con leyes ajenas, sin falsas alarmas en otros 300, y resolvió el 98,4 % de las tareas frente al 96,7 % del mejor rival. **Pero casi toda la ventaja sale en familias cuyo mecanismo ya estaba en su biblioteca.** Fuera de ella no hay ventaja demostrada, y con excepciones raras solo avisó en 11 de 100 mundos. Ver el [criterio para aprobar](../../agente_conjunto/PREREGISTRO.md) y el [diario con el pronóstico](../../agente_conjunto/DIARIO.md).

**Pregunta:** ¿puede darse cuenta de que su catálogo no basta y ampliarlo sin inventarse leyes?

- **Mundos:** 12 familias de leyes ocultas hasta el examen, con ruido y acciones que no siempre se pueden deshacer. Las ha escrito otra IA que no vio el agente, no una persona de fuera. Que el agente se hiciera sin ver el examen se apoya solo en la palabra de quien lo construyó ([auditoría 01](../01/INFORME.md)).
- **Rivales:** métodos clásicos fuertes con el mismo presupuesto. Un modelo de lenguaje queda para más adelante: no se encontró ninguno preparado en el Mac.
- **Se cuenta todo:** preguntas, comprobaciones, cálculo y aprendizaje previo.
- **Criterio propuesto:** detectar al menos el 50 % de las leyes ajenas con un 1 % de falsas alarmas como mucho, y resolver más tareas que el mejor rival. El detector anterior, en 540 mundos de ese tipo, detectaba el 0 %.
- **Si no lo cumple,** esta vía no está descubriendo nada nuevo y habría que replantearla.

---

## 6. Qué falta para hablar de algo general

- **Inventar vocabulario.** Hoy combina piezas que puso el diseñador. No crea piezas nuevas que luego le sirvan para el siguiente mundo.
- **Mejorar su propia forma de aprender.** Hay una primera máquina en prácticas (`automejora/maquina`), sin examen. Las [reglas de la prueba](../../automejora/REGLAS.md) ya están congeladas: tres pasos (usa piezas que ha inventado, le sirven en otro tipo de mundo, aprende a aprender), en vidas de 100 mundos y frente a rivales con memoria. 
- **Mundos reales:** ruido, imágenes, lenguaje, datos incompletos y cambios.
- **Escala.** Son mundos de decenas a miles de estados.
- **Notar excepciones raras.** Si la ley falla entre el 1 y el 10 % de las veces, el agente avisa en 11 de 100 mundos.
- **Reconocer la situación** en la que está, que es el cuello de botella para reutilizar planes.
- **Una sola máquina** que haga varias tareas distintas. Hay muchas pruebas sueltas, cada una con su programa.
- **Alguien de fuera** que lo revise.

## 7. Qué está sin cerrar en este documento

- El refutador de Cognition Zero revisó 12 afirmaciones. **No llegó a** H65, H66-B, H70 (búsqueda por los dos lados), H71, la prueba ciega de H115, H118, H120, H130, H100 (calibración) ni la unión con memoria de H97. Las [auditorías 10](../10/INFORME.md) y [12](../12/INFORME.md) han repetido después parte de H65, H70, H71 y H97.
- Varias cifras con **(R)** son del propio refutador y nadie intentó tumbarlas aparte: 179 (H140), 36 % (H99), 80–100 % (H74) y los cruces de H80 y H81.
- Ya pasaron los revisores de Interacciones y WeightLab, y sus cambios están aplicados. El de matemáticas se cortó: sus cuentas estaban hechas y cuadran, pero no revisó las fuentes citadas ([resumen](../../agentes/refutar_mates/INFORME.md)).
- De Interacciones solo siguen sin aparecer XXXIII, XLIII y el código de LV. Los originales de X a XX, XXIII, XXIV, XLIV, LI, LVIII y LIX **están en el ZIP del traspaso del 23-12**, menos algunos registros y datos grandes. Falta auditarlos, salvo XLIV.
- 9 conversaciones de diciembre están sin resumen y un enlace compartido no se pudo abrir.

## 8. Dónde está cada cosa

| Tema | Informe |
|---|---|
| Intento de refutación | [cz_refutar](../../agentes/cz_refutar/INFORME.md) y [matemáticas](../../agentes/refutar_mates/INFORME.md) |
| Todos los resultados, uno por fila | [Matriz](../../MATRIZ_INTERACCIONES.md) (199 de Cognition Zero) |
| H65 y H66 | [cz_h65_h66](../../agentes/cz_h65_h66/INFORME.md) |
| H67 a H74 | [cz_h74](../../agentes/cz_h74/INFORME.md) |
| H75 a H82 | [cz_h75_h82](../../agentes/cz_h75_h82/INFORME.md) |
| H90 a H100 | [cz_h90_h100](../../agentes/cz_h90_h100/INFORME.md) |
| H101 a H115 | [cz_h101_h115](../../agentes/cz_h101_h115/INFORME.md) |
| H110, H118 y H120 | [cz_h110_h120](../../agentes/cz_h110_h120/INFORME.md) |
| H116 | [cz_h116](../../agentes/cz_h116/INFORME.md) |
| H130 y H140 | [cz_h130_h140](../../agentes/cz_h130_h140/INFORME.md) |
| IAG‑Q y PHI | [informe](../../phi/INFORME.md), [índice de las 153](../../PHI_RECOVERY/INDICE_PHI_001-153.csv) |
| COGNITION_01 | [resultado](../../cognition_zero/cognition_01/RESULTADO.md) |
| Origen de los archivos | [procedencia](../../cognition_zero/PROCEDENCIA.md) |
