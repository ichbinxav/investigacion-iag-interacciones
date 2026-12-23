# Criterio fijado antes de medir (23-12-2026)

**Problema.** Reconocer un dígito manuscrito (`sklearn.datasets.load_digits`, 1797 imágenes reales de 8x8) leyendo solo parte de la imagen.
La imagen se divide en 12 zonas: 4 franjas de 2 filas x 3 grupos de columnas (0-2, 3-4, 5-7). Leer una zona cuesta sus píxeles: 6, 4 o 6. Todo: 64.
En cada paso se elige QUÉ zona leer o si se para y se responde.

**Modelo con información parcial.** Mezcla gaussiana con 3 centros por dígito y covarianza común; con cualquier subconjunto de zonas da probabilidades exactas del modelo (marginaliza lo no leído). Se entrena solo con la parte «modelo».

**Referencia.** La respuesta de ese modelo con los 64 píxeles, coste 64. Fallo = responder un dígito distinto del de la referencia (no de la etiqueta real; el acierto real se informa aparte).

**Riesgo.** 5 % de fallos, confianza del 95 %.

**Reparto** (al azar, por semilla): 500 modelo / 900 política / 397 examen. 20 repartos, semillas 0-19. El núcleo aprende con los 900.

**Exploración.** Para poner a punto el adaptador solo se usan 1200 imágenes («fondo», permutación con semilla 12345), repartidas en 450/500/250 u otra partición interna. Las otras 597 («reserva») no se miran hasta el examen. Los 20 repartos usan las 1797, así que parte del examen se vio al explorar; por eso se informa también del coste solo en los casos de examen que son de la reserva.

**Rivales.** Todos usan el mismo modelo y los 900 casos enteros, sin apartar nada. Umbral: se recorre de más seguro a más barato (60 cuantiles) y se para en el primero con `nucleo.cota(fallos, 900, 0.05) > 0.05`. Cada rival es una sola familia y gasta todo el 0.05 (el núcleo reparte el suyo entre tres y prueba con el 45 %: es ventaja para el rival).
- R1 orden fijo + parada por confianza (probabilidad máxima del modelo). Orden voraz: la zona que más acuerdo con la referencia añade por píxel, aprendido con los 900.
- R2 orden guiado + parada por confianza: lee la zona que, según el modelo, más separa por píxel a los dos dígitos más probables.
- R3 orden fijo de R1 y siempre el mismo número de zonas (sin mirar el caso).
- R4 orden guiado + parada por estabilidad: probabilidad, según el modelo, de que lo no leído no cambie la respuesta. Es un rival duro: usa los mismos rasgos que se dan al núcleo.

**Veredicto.** «Mejor rival» = el de menor coste medio en los 20 repartos. Diferencia emparejada por reparto; intervalo del 95 % con la corrección de Nadeau-Bengio (los repartos se solapan).
- gana: diferencia media negativa e intervalo entero por debajo de 0.
- empata: no gana y el coste medio es como mucho un 3 % mayor.
- pierde: lo demás.
Se informa también de los fallos en examen de todos y de en cuántos repartos se supera el 5 %.

## Enmienda (tras explorar en el fondo con semillas 100-103 y ANTES de lanzar ningún examen)
- El adaptador pasa de V1 a V2: 5 rasgos en vez de 8, y acciones «todos» (zona que más reduce el error esperado contando a todos los dígitos), «par» (la de R2) y «fija».
- El veredicto sigue siendo contra R1-R4, como se fijó. Se añaden controles más duros, que usan a mano las piezas del adaptador con los 900 casos: R5 todos+confianza, R6 todos+estabilidad, R7 par+ganancia, R8 todos+ganancia (parar cuando la mejor lectura ya promete poco). Se informa del veredicto que saldría contra el mejor de R1-R8, para separar lo que aporta el núcleo de lo que aportan los rasgos.
- El adaptador queda congelado aquí; no se cambia después de ver el examen.
