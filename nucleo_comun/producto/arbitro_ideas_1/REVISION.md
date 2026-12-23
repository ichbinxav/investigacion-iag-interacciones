# Revisión severa de seis trabajos (23-12-2026)

## Conclusión
**La matemática central aguanta casi entera; fallan varias cifras y frases de alcance.** Ninguno demuestra un ahorro de energía, tiempo o dinero, ni el 50 % en el 60-70 % de los sistemas, y ninguno lo afirma. En esta lista no hay ningún trabajo nulo: llegaron los seis.

Lo aprovechable para el producto:
1. **«Basta»** es viable: exacto si se conoce el sistema y qué casos son posibles; con riesgo si solo hay ejemplos.
2. **«Con menos no se puede»** es viable con regla conocida, catálogo pequeño o ruido conocido. No sale solo de ejemplos si las lecturas no se repiten.
3. El mínimo siempre es **para un menú de lecturas, un orden de lectura y una lista de casos**. Al cambiar uno de los tres, cambia la cifra. Dos informes lo olvidan al resumir.

## Qué hay que corregir antes de usarlos
| Trabajo | Error | Corrección |
|---|---|---|
| simplifica | **El mínimo de 11 rasgos usa la mediana de todos los datos, también los de examen**, y no lo dice | Con la mediana solo de ajuste, el mínimo es **10** (hay juego de 10 y no de 9) |
| simplifica | Las cifras de examen de dígitos (4,6 % y 14 %) se atribuyen a «el conjunto que basta» | Son de un juego de 9 píxeles que **no basta**: deja mezclados 16 patrones del propio ajuste |
| ley_ahorro | «El 1 % más lento necesita hasta 287 lecturas» | 287 es donde **empieza** ese 1 %. La regla llega a 500; en mi repetición ese 1 % promedia 370 |
| ley_ahorro | La demostración del Teorema 4 falla en los pasos 3 y 5 | El enunciado se salva; arreglo abajo |
| ley_ahorro | «El ahorro total no pasa de p(1−suelo/rival)−h» | Solo si el resto del gasto no cambia. Si leer menos permite apagar algo, puede pasar; el Teorema T6 de «composicion» lo contempla |
| termo | «Falta un factor de 2,2 a 5,5» y «salvo un factor constante» | Se calcularon filas con γ=0,5 y suelo 0, y el informe no las muestra. Con sus propias cotas el factor es 18,8 (γ=0,5, N=10⁶) y crece sin límite con N si γ>1/3 |
| termo | «Entre 3,7 y 7,4 veces lo necesario» | Es solo con 897 consultas. Con 8.970, sus resultados dan hasta **13,6** |
| composicion | «Misma respuesta en las 900», como MEDIDO | El programa compara la lectura completa consigo misma, no la respuesta al parar. Lo he medido bien: 0 cambios de 900. La cifra vale; su prueba no valía |
| precision | «Cualquier método infalible necesita 42,5 bits» | Solo si cada dato se lee del bit alto al bajo. Con bits en cualquier orden, el certificado mínimo medio es **35,0** |
| precision | La cascada sirve a quien «tolere un 1 % de error» | En cáncer cambió 3 de 191 (1,6 %), con cota superior del 4,0 % al 95 % |

## 1. ley_ahorro
- **Teorema 1 y 2: se sostienen.** Repasé cada paso y el caso a mano (W=n/2, K=n). El Teorema 2 da un suelo, no el mínimo.
- **Teorema 3: se sostiene** con ruido gaussiano independiente, σ conocida y lados equilibrados para cada margen. Las tablas cuadran.
- **Teorema 4: enunciado correcto, demostración con hueco.**
  - *Contraejemplo a la demostración.* x₁ uniforme, celdas de anchura η, segunda lectura igual a x₁. El paso 3 sortea x₁ y, aparte, el resto dentro de la celda: la copia deja de coincidir con x₁. Un solo caso ya delata el mundo falso, luego no «se ven exactamente igual».
  - *Arreglo.* Sortear primero la celda j y después **el caso entero** entre los de P con celda j y respuesta g(j). La lectura 1 sigue revelando la celda, así que basta. Al promediar sobre g, un caso tiene exactamente la ley P y dos solo se delatan si comparten celda. Vuelve la cota α + m²η/2. Es la construcción que usa bien «cota_verificacion».
- **240 pruebas del suelo:** ninguna función constante se descartó. No repetí el óptimo exacto.
- **Rival flojo para el ahorro.** La mejor cantidad **fija** no es la mejor práctica: las paradas secuenciales de Wald existen desde los años 40 y son lo que aquí se usa. El 39-90 % es ventaja de lo conocido sobre lo fijo, no de este trabajo.
- **100 dígitos:** el suelo 0,98 es el valor trivial 1−2δ, pero la lectura es correcta: en 10 sorteos míos, el mejor bloque único falla entre el 0 % y el 1 %.
- **Novedad:** no la reclama. «Decision Quotient» ya ocupa parte de la definición.

## 2. cota_verificacion
El mejor de los seis.
- **Teorema 1: se sostiene.** Bollobás está bien aplicado y el caso extremo necesita todos los gemelos.
- **Cambio esfuerzo/suelo y caja negra: se sostienen**, incluida la tabla de 64 votos.
- **Teorema 2: se sostiene.** El acoplamiento es correcto. Los «114.000 casos» son **como poco**, con respuesta a cara o cruz y detección del 80 %. El resumen omite esas condiciones.
- **Horquilla: se sostiene.** El techo exige que no quepa otro bloque **mínimo**.
- **Árboles: sin comprobar** de forma independiente; las cifras coinciden con el archivo. El mínimo supone posible cualquier combinación de píxeles; con imágenes reales podría ser menor.
- **Antecedente que falta.** «Gemelo» y «conjunto que basta» son las explicaciones contrastivas y abductivas, con dualidad por conjuntos de impacto [publicada en 2020](https://hal.archives-ouvertes.fr/hal-03317618/file/From%20Contrastive%20To%20Abductive%20Explanations%20and%20Back%20Again.pdf) (visto en el buscador). Hay que citarlo.
- De Beretta, Harms y Koch confirmé título y resumen. El resumen no menciona las parejas; ese detalle queda sin comprobar.

## 3. termo
- **Teorema 1: se sostiene para número de mensajes.** La tabla inicial promete de más con «también en media y con riesgo».
  - *Contraejemplo.* 2²⁰ casos, cada uno con su respuesta, y δ=10 %. Con azar compartido se calla el 10 % de las veces: 18 bits de media. La resta log₂(1/0,9) predeciría al menos 19,85. Esa resta vale para longitud fija, no para la media.
  - Si cada caso tiene una sola respuesta válida, el mínimo es simplemente enviar la respuesta.
- **Teorema 2: las dos cotas se sostienen; el «factor constante», no** (tabla de arriba). «Basta» y «hace falta» no se cierran.
- **Teorema 3: se sostiene.** Su enumeración solo probó 19 situaciones; hice las 139 con suma positiva y d=8: 0 fallos.
- **Modelo suelto sin certificado: se sostiene**, y es casi una definición.
- **Dígitos:** cifras correctas y rival favorecido. Que pierda su código está bien contado.

## 4. simplifica
- **Teorema 1, dureza y algoritmo perezoso: se sostienen** y son conocidos.
- **Unicidad:** en productos, sí. «Fuera del producto no» debe decir «**puede no serlo**»: su propio ejemplo D={00,01,11} no es producto y tiene mínimo único {2}.
- **Cáncer, 11 de 30:** correcto **para sus datos binarizados**. Un buscador mío, sin su resolvedor, encuentra 11 y descarta 10. Pero con el corte sin fuga el mínimo es 10. Un cambio en 126 de 17.070 celdas mueve el «mínimo exacto»: es una propiedad de esa tabla, no de la enfermedad.
- **El voraz «también encuentra 11»** es suerte de desempates: el mío da 12 en los mismos datos.
- **Certificado no entregado:** no guardó los 149 conflictos, solo el número. Un tercero no puede comprobarlo.
- **El fallo en examen se queda corto en el resumen.** Además del 4,2 % que contradice, un 31 % cae en patrones sin respuesta. Solo resuelve bien 123 de 190 (65 %).
- *Control:* con etiquetas barajadas el voraz necesita 21-23 rasgos. Los 11 recogen señal real, pero no garantizan casos nuevos.

## 5. composicion
- **T1 a T8: se sostienen**, repasadas una a una. Son elementales o conocidas, como dice.
- **T6** exige que no se mueva trabajo entre bloques. Agrupar carga puede ahorrar energía sin quitar trabajo; lo avisa.
- **56 % de lecturas: reproducido** (55,99 %). Frente a no leer los píxeles de coeficiente cero queda en 33 %. Solo son lecturas, sin restar las cuentas de la parada.
- **Error 0,006 del registro:** un conjunto, un clasificador y casi una sola interacción. No prueba que la hipótesis valga en cadenas de IA.

## 6. precision
- **Suelo, mínimo por planos, Teoremas 1 y 2: se sostienen** con lectura del bit alto al bajo. El suelo por caso solo se conoce después: es una auditoría, no algo alcanzable.
- **Rival elegido en el resumen.** El «78 % menos» es contra la precisión uniforme (224 bits). Contra el presupuesto fijo ordenado de su propia tabla (137) es un **64 %**. Reconoce bien que no supera a la cascada.
- **Patente: más grave de lo que dice.** Consulté [US 11562235](https://patents.google.com/patent/US11562235) con un lector automático: de IBM, figura activa con vencimiento previsto en 2041. La reivindicación 1 cubre predecir un resultado negativo en una ReLU con un umbral por ciclo y cortar el cálculo. Debe verla un especialista antes de vender circuitos. No es una opinión legal.
- **Antecedente que falta:** [DSLOT-NN, 2023](https://arxiv.org/abs/2309.06019) (resumen leído) ya procesa primero el dígito alto y corta las salidas negativas.
- Las cifras de ANSMET quedan sin comprobar: no pude extraer el texto.

## Cómo lo comprobé
Criterio previo en «CRITERIO.md». Programas: «comprueba.py» y «cancer_k.py» (este, añadido tras ver el primer resultado de cáncer). Salidas: «comprueba.json», «cancer_k.json». Unos segundos de cálculo, con turno. No repetí enteras las simulaciones de los seis trabajos ni leí completas las fuentes.
