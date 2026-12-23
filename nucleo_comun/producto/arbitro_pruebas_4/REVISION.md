# Revisión de cuatro trabajos: mantenimiento, robots, pruebas de software y laboratorio

## Conclusión
**Los certificados de «basta» aguantan. Las ventajas frente a un buen rival, en general, no.** Ninguno demuestra ahorro nuevo de dinero ni de energía.

- **Mantenimiento:** el 30,4 % menos de lecturas depende de un rival flojo. Contra tres ritmos queda en 8,8 %, y en 4,0 % con la tabla que de verdad cabe en el aparato.
- **Robots:** el teorema 1 falla en el «no se puede» si el robot sabe que no ha chocado; se arregla con una hipótesis. Ejecuté su guion en parte: la mejora existe solo contra rivales toscos y la idea ya está publicada.
- **Software:** correcto y honesto; su propia idea fracasó. «Cero escapes» se apoya en solo 9 cambios que rompían algo.
- **Laboratorio:** el más sólido. Añadí el rival en matriz que faltaba y casi nada cambia. El método es conocido desde 1959.

Los cuatro trabajos se entregaron: en esta lista no hay ningún null. Leí los cuatro informes enteros, sus criterios y sus guiones.

## 1. Mantenimiento («simulacion»)
**El calendario óptimo se sostiene (DEMOSTRADO).** Revisé los cuatro pasos y no encontré fallo. Es el mínimo entre métodos que solo conocen las lecturas y g, y que aciertan siempre. Con otros sensores o carga conocida puede haber menos.

**El 30,4 % no se sostiene frente a un rival fuerte (MEDIDO por mí, D = 1 h, mismas 300 historias, 0 tardías en todos):**

| Método | Lecturas | Ventaja de la propuesta |
|---|---:|---:|
| Dos ritmos (su rival) | 214.062 | 30,4 % |
| Tres ritmos, umbrales 0,65 y 0,93 | 163.437 | **8,8 %** |
| Propuesta exacta | 149.044 | |
| Propuesta con la tabla de 16 tramos de «adaptador.c» | 156.922 | **4,0 %** frente a tres ritmos |

Los umbrales se eligieron solo con las 60 historias de ajuste, entre 10 valores; uno cae en el borde, así que ese rival aún podría mejorar. Tres ritmos tienen la misma garantía. El criterio previo pedía un 20 % menos de lecturas: solo se cumple contra dos ritmos.

**Batería.** Que apenas cambia se sostiene como deducción: he leído en la ficha los mismos 10, 8, 5 y 3 años. El modelo cobra cada lectura como un envío, y su ajuste falla en un punto (6,1 años frente a 5).

**El suelo de muestras es flojo; aquí va el exacto (DEMOSTRADO).** Hipótesis: N muestras, cuadrados entre 0 y M, K = ⌈N/R⌉, riesgo de callar una alarma como mucho α, y **ninguna** falsa alarma en la señal nula.
1. En la señal nula, sea n el número (quizá aleatorio) de posiciones leídas. Se esconden K golpes de cuadrado M al azar. No se ve ninguno con probabilidad f(n) = C(N−n,K)/C(N,K), y entonces se dice «sana». Luego E[f(n)] ≤ α.
2. f es convexa y decreciente. Por Jensen, f(E[n]) ≤ α (f extendida por tramos rectos). Así que E[n] es al menos el punto donde f vale α; en enteros, el primero es n*.
3. Se alcanza, salvo el redondeo: leer n* al azar; si todo es cero, «sana»; si no, leerlo todo. Toda señal en alarma tiene al menos K posiciones no nulas, así que se calla con probabilidad ≤ α. ∎

Con N = 25.600, K = 100 y α = 0,1 % sale **n* = 1.706**, no 255. Su método usa 5.920: unas 3,5 veces el suelo, no 23. No reclamo novedad.

**Otras pegas**
- Las 5.920 posiciones se sortean con repetición; las distintas son unas 5.285 (DEDUCIDO). El certificado no se rompe.
- 0 fallos en 3.000 mezcla tres tipos de alarma. Por tipo son 0 de 1.000: solo descarta más de un 0,3 %.
- La ficha del sensor citado da un máximo de 8.100 muestras por medida (leída con extractor). La prueba usa 25.600: no está claro que ese aparato pueda hacerla.
- El examen se vio en varios intentos y el caso de carga se rediseñó tras verlo. Lo declaran, y no favorece a la propuesta.
- «97 y 96 tardías» también le pasa casi igual al rival de dos ritmos (93 y 96).
- **Patente US 11493379** (Augury): leí parte de la [página](https://patents.google.com/patent/US11493379B2/en), no las reivindicaciones. Describe ajustar la frecuencia de muestreo según el estado detectado de la máquina. La vida útil que menciona en ese pasaje es la del **sensor**. La US 12553766 no se pudo abrir.
- Los 38 bytes: compilé «adaptador.c» y salen 38.

## 2. Robots
**Teorema 1: «basta» se sostiene; «no se puede» es falso si cuenta como información que aún no ha habido choque.** El robot siempre sabe eso, y el texto no lo excluye con claridad.

*Contraejemplo (DEMOSTRADO).* r = 1, w = 1, N = {(−1,01; 0)}. El robot está quieto en el origen hasta t = 1, va a velocidad 3 hasta t = 1,1 (x = 0,3) y entonces frena a 30: se para en x = 0,45 a los 0,1 s.
1. El criterio falla: la distancia final a N es 1,46 y no supera 1 + 1,2. El teorema diría «no se puede garantizar».
2. Si no hubo choque hasta t = 1, el obstáculo ha rodeado el disco unidad por fuera con un camino ≤ 1. Ha girado como mucho 1 radián, así que el coseno de su ángulo es ≤ −0,54.
3. Su distancia al centro c ≥ 0,3 era al menos √(1 + 1,08c + c²). Desde entonces recorre como mucho 0,1 + τ, con c(τ) = 0,3 + 3τ − 15τ².
4. Si τ ≤ 0,05, c ≥ 0,3 deja una distancia de al menos 1,189 − 0,15 = 1,039. Si τ > 0,05, c ≥ 0,41 deja al menos 1,26 − 0,2 = 1,06. Las dos superan r = 1: no puede chocar. ∎

*Arreglo (DEMOSTRADO).* Añadir: «el criterio se ha cumplido en todo instante anterior desde la lectura». Entonces, para todo s anterior, dist(c(s), N) > r + w·s: ningún obstáculo posible ha podido chocar todavía, el obstáculo del paso 2 no queda excluido y el «si y solo si» vale. Es justo el caso de uso: saber cuándo caduca por primera vez.

**Proposición 2 y teorema 3: se sostienen.** La primera vale solo recién mirado y si la única maniobra es frenar de inmediato.

**Plazos: se sostienen.** Rehíce la cuenta: 1,137 s y 0,169 s.

**Ejecuté lo que faltaba (MEDIDO).** Copia sin cambios de su guion: no cabe en 30 s; terminó la parte B y el ajuste de la A. Después corrí la parte A con la mitad del examen (semillas 100-103):

| Barridos por densidad baja, media, alta | Total | Metros |
|---|---:|---:|
| Siempre | 1.600 + 1.600 + 1.600 = 4.800 | 118,65 en cada densidad |
| Periodo fijo ajustado | 268 + 268 + 400 = 936 | igual |
| Plazo calculado al mirar | 110 + 158 + 202 = 470 | igual |
| Mirar lo más tarde posible | 41 + 60 + 81 = **182** | igual |

Son un 61 % menos de barridos que el mejor rival del guion y ningún «sí» falso. **No lo vendería como ventaja:**
- El rival «plazo» usa una cuenta tosca: holgura / (v + w). A velocidad constante, un autodisparo que simule al mirar la misma condición paso a paso daría los mismos instantes. Ventaja esperada frente a ese rival: ninguna (DEDUCIDO).
- La prueba es fácil: el avance es idéntico en todos los métodos y, con objetos al doble de velocidad, tampoco hubo ningún «sí» falso. El control que debía fallar no falló; «0 falsos» prueba poco.
- Son barridos simulados, no energía. Solo medio examen.

**Parte B, tramos rectos:** la franja con mitades hace 7.943 consultas frente a 11.187 del mejor método con d − r (29 % menos), y 2.485 frente a 1.743 de la cota inferior en tramos libres. No cumple su criterio al pie de la letra: 9 tramos libres se declaran con choque y se exigían cero discrepancias. Es prudente, no peligroso.

**Novedad: ya se conocía.** Pude leer el artículo que ellos no abrieron: [Yel, Lin y Bezzo, 2020](https://par.nsf.gov/servlets/purl/10188558). Usa conjuntos alcanzables y autodisparo para decidir la próxima lectura del telémetro, con garantía, obstáculos móviles y experimentos con un cuadricóptero.

**Energía:** 24,11 W de 60,41 W, 23,3 W de motores y 31,03 % coinciden con la tabla del [artículo](https://arxiv.org/html/2511.20467v1), leída con extractor. Ojo: parte de aquella mejora viene de los motores (de 23,3 a 17,7 W), no del cálculo.

## 3. Pruebas de software
- **Teoremas 1, 2 y 3: se sostienen.** El 2 es relativo a quien no analiza el código, y el informe lo dice. Los 16.430 programas cuadran con mi cuenta: 2, 6, 74, 16.430.
- **Fracaso de su idea: se sostiene.** 491,4 ms frente a 491,7. La diferencia del 0,06 % es ruido, no una mejora. Una sola prueba pesa el 43 % del total del rival.
- **El rival no es una herramienta real:** es una selección por función escrita por ellos. El 51 % depende de un sobrecoste inestable: 3,8 veces en el examen y 4,5 en desarrollo.
- **Hueco en el riesgo.** «30 cambios limpios descartan más de un 9,5 %» usa mal el denominador si se pregunta cuántos cambios **malos** se escapan. Solo 9 rompieron algo: 0 de 9 solo descarta más de un **28,3 %**. Igual con los 2.995: deben ser cambios defectuosos si se promete no perder defectos.
- **Memorias compartidas:** el ejemplo es correcto; el peligro existe, pero en su examen no causó escapes.
- **Facebook:** [resumen](https://arxiv.org/abs/1810.05286) comprobado: coste a la mitad, más del 95 % de fallos y del 99,9 % de cambios defectuosos.
- **Auditor como producto:** conjetura sin ningún cliente consultado.

## 4. Laboratorio
- **P + ⌈N/g⌉ y suelo medio: se sostienen.** El primero es el mínimo para **probar** un resultado ya conocido, no para descubrirlo.
- **23-27 %: se sostiene, con matiz.** Faltaba la matriz. La calculé (filas y columnas, tamaño óptimo hasta 16, sin error):

| Prevalencia | Matriz | Mejor de 1-3 fases | Adaptativo | Ahorro corregido |
|---|---:|---:|---:|---:|
| 1 % | 0,154 | 0,139 | 0,107 | 22,8 % |
| 2 % | 0,212 | 0,209 | 0,152 | 27,2 % |
| 5 % | 0,380 | 0,377 | 0,288 | 23,6 % |
| 10 % | **0,583** | 0,586 | 0,473 | 19,0 % |

  Es la ventaja de un método **conocido** con más rondas sobre otros conocidos con menos. El procedimiento encajado óptimo es de Sobel y Groll, 1959 ([revisión](https://pmc.ncbi.nlm.nih.gov/articles/PMC6896989), vista solo en el buscador).
- **Con ensayo que falla:** se pierden más positivos. Sin igualar sensibilidad no hay ahorro demostrado. Lo admiten.
- **Panel, 52 %: se sostiene como determinaciones en esos datos.** Pero el rival justo se añadió después, los 200 repartos reutilizan a 442 personas, no hay examen externo y se pincha a más gente (40,9 % frente a 36,1 %). La referencia es la puntuación del propio modelo, no la enfermedad.
- **31,5 % máximo sin riesgo:** correcto solo para esa puntuación lineal, esos rangos supuestos y contando igual cada determinación.
- **15,5 determinaciones por extracción:** 0,7509 / 0,0484 = 15,5. Correcto.
- **Huella 63, 95, 90 y 94 %:** comprobado en [MJA](https://www.mja.com.au/journal/2020/212/8/carbon-footprint-pathology-testing).

## Qué hacer
1. Mantenimiento: retirar el 30,4 % como ventaja y citar 8,8 % (4,0 % con la tabla). Cambiar «23 veces el suelo» por 3,5.
2. Robots: añadir la hipótesis, citar el artículo de 2020 y comparar con un autodisparo exacto en escenas donde haya que frenar.
3. Software: dar el riesgo sobre cambios defectuosos.
4. Laboratorio: comparar a igual sensibilidad antes de hablar con un cliente.

## Lo que no comprobé
Que algún cliente pagaría; normas ISO; energía en aparatos; adaptadores funcionando; que los exámenes se lanzaran una sola vez (solo cuadran horas y huella del guion); y la fuerza bruta del calendario, que leí pero no repetí.

Archivos: "PREVIO.md" (criterios antes de calcular), "comprueba.py" y "comprueba.txt" (matriz y suelo; se cortó por tiempo antes del calendario), "calendario3.py" y "calendario3.txt", "robots_copia.py" y "robots.txt", "robots_A.py" y "robots_A.txt". El primer intento de "calendario3.py" falló por un nombre repetido y lo corregí sin tocar el cálculo.
