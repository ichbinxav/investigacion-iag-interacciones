# Arbitraje: buscadores, vídeo, redes y almacenamiento (23-12-2026)

## Conclusión
- **Los teoremas principales resisten** dentro de su modelo. Hay dos casos límite mal cubiertos (redes sin energía; vectores de norma 1).
- **Ningún trabajo demuestra un ahorro del 50 %** frente a un buen rival, y ninguno lo afirma. No hay energía, tiempo ni dinero medidos en ninguno.
- **Dos conclusiones negativas de buscadores son demasiado fuertes**: el margen restante y lo que «obliga» a leer un índice por listas dependían de decisiones del guion.
- **En vídeo, el rival estaba mal ajustado.** Con luz corregida y otro umbral, las sumas de bloque no fallan con el objeto mínimo aislado y leen 16 veces menos. La garantía sigue valiendo: con objetos de dos signos fallan.
- **Redes** aguantó un rival nuevo. Todo depende de conocer la energía total, y los canales son inventados.
- **Almacenamiento:** el 27 % es un cálculo contra un rival cuyo uso real no se comprobó. Frente a discos revisados por separado queda un 4-6 %.
- **Entregas:** llegaron los cuatro trabajos. En esta tanda no hay ningún null.

Leí enteros los cuatro informes, sus guiones, criterios y salidas (los ficheros JSON más largos, en parte o por tabla). Mis pruebas reutilizan exámenes ya vistos: sirven para refutar, no para confirmar métodos. Criterio previo: `CRITERIO.md`.

## 1. Buscadores
**Mínimo por prefijos: SE SOSTIENE (DEMOSTRADO, exacto, solo en ese modelo).** El cambio de los restos es válido porque queda al menos una coordenada libre.
- Hueco menor: «también vale con vectores de norma 1» falla en el nivel 0. Si se sabe que |x|=1, sin leer nada ya hay cotas finitas. Contraejemplo: k=1, consulta e1, a=e1, b=−e1. Leer solo b certifica a, porque ninguna distancia puede superar la de b. M obliga a leer también a. Es un caso de frontera, pero hay que quitar la frase o cambiar las cotas del nivel 0.
- El teorema no cubre la versión int8 medida. El informe lo dice.

**0 fallos y bytes leídos: SE SOSTIENE (MEDIDO).** Reproduje dígitos exacto: 23.277,8 bytes, mínimo 17.394,7, 0 fallos. No vi fuga: base PCA y niveles salen de la base y del ajuste. Dos matices: en el sintético el rival quedó en 0,986 de recall en examen, bajo su objetivo de 0,99; y girar la consulta va aparte.

**«Por esta vía no se llega al 50 %»: FALSO como está escrito.** Ese mínimo incluye un peaje fijo: 8 dimensiones + 4 bytes de norma por vector. Son 14.364 de 17.395 bytes en dígitos y 72.000 de 82.458 en el sintético. Con norma de 1 byte, cota segura y arranque en 6 dimensiones (elegido en ajuste):

| Bytes por consulta | Dígitos (300 consultas) | Sintético (60 consultas) |
|---|---:|---:|
| Mínimo publicado | 17.395 | 82.458 |
| Mínimo nuevo | 11.509 | **52.691** |
| Cascada real nueva (0 fallos) | 18.779 | 99.422 |
| Rival publicado | 22.012 | 131.144 |
| Rival, también con norma de 1 byte | 18.421 | 113.144 |
| Mínimo nuevo / rival publicado | 0,52 | **0,40** |
| Mínimo nuevo / rival mejorado | 0,62 | **0,47** |
| Cascada real / rival mejorado | 1,02 | 0,88 |

El límite del 37 % en el sintético era de la rejilla, no de la vía. **Pero el ahorro real sigue lejos del 50 %**: un mínimo con orden perfecto no es un método.

**«El certificado exacto obliga a leer 78-100 %»: FALSO como obligación.** Solo se usó la cota con el centro más cercano. Con todos los pares de centros y el radio de cada lista, igual de exactas y precalculables, el sintético baja de 75,0 % a **56,4 %** y dígitos de 79,1 % a 73,5 %. Guardando la distancia de cada vector a su centro: 52,8 % y 53,0 % de vectores enteros, más un número leído por vector de las listas abiertas. El 75,0 % difiere del 78,0 % publicado porque el agrupamiento parte de otro azar. Son lecturas mínimas conocida ya la distancia k-ésima; un recorrido real leerá algo más. El isótropo no lo repetí. La parte calibrada (16/26/97 %) sí se sostiene como media, y es control conforme conocido.

**Fuentes: SE SOSTIENEN.** Leí el resumen de [PQR-Search](https://arxiv.org/abs/2611.07579) (garantía por consulta; 2,5 veces la latencia de HNSW) y pasajes del artículo: teoremas 7-9, con cotas de sondeo y dificultad condicional. [ConANN](https://www.vldb.org/pvldb/vol19/p29-horchidan.pdf), leído por pasajes: control conforme del riesgo e integración en FAISS.

**«Lo vendible es auditar»: SIN COMPROBAR.** Sin clientes, sin HNSW, sin RaBitQ por listas y sin vectores reales grandes. La cascada recorre todos los vectores: su coste crece con la base, y HNSW podría cambiar la comparación por completo.

## 2. Vídeo
**M lecturas por ventana: SE SOSTIENE (DEMOSTRADO).** Suficiencia y minimalidad, exacto, sin ruido, fondo conocido y lecturas de un píxel. Las cajas disjuntas y el barrido instantáneo son correctos. Técnica conocida.

**Cota (1−ε−α)M: SE SOSTIENE (DEMOSTRADO).** Es solo minimalidad. Que M lecturas basten con ruido depende del umbral, del contraste y de releer positivos.

**Recuento N−K+1: SE SOSTIENE; la moraleja tiene un HUECO.** «Casi no ahorra» exige K mucho menor que N. Con K=N basta un píxel sin cambio para decir que no.

**Prueba 0 frente a 3.000 de 3.000: los números SE SOSTIENEN, la comparación tiene un HUECO serio.**
1. El examen se genera con la misma hipótesis del certificado: su 0 % confirma el teorema, no su utilidad.
2. Entre configuraciones de igual coste, el guion elige el **umbral más alto**, el más frágil. En «solo puntos», la geometría obliga a fallar el 77,8 %; se publicó 91,4 % (DEDUCIDO).
3. A las sumas de 8×8 no se les ajustó el umbral ni se corrigió la luz. Fijando umbral solo con escenas vacías y dividiendo por la mediana de la luz (700 casos por celda, MEDIDO):

| Fallos | 8×8 (12,8 conv.) | 16×16 (3,2) | 32×32 (0,8) |
|---|---:|---:|---:|
| Objeto mínimo, publicado | 39,4 % | — | 100 % |
| Objeto mínimo, corregido | 0 % | 0 % | **0 %** |
| Mínimo claro junto a oscuro, publicado | 37,1 % | — | 100 % |
| Mínimo claro junto a oscuro, corregido | 0 % | 9,1 % | **62,9 %** |
| Falsas alarmas, corregido | 0 % | 0,14 % | 0,14 % |

Con objetos de un solo signo y luz global, el certificado gasta 16 veces más **sin** ganar en fallos. Con dos signos, las sumas grandes fallan y la garantía sí distingue. En esta simulación la luz es un único factor; con sombras locales la corrección sería peor. El informe ya avisaba de que las sumas pueden bajar el mínimo.

**Sensor por filas, 2.048 conversiones: SE SOSTIENE (DEDUCIDO).** 16 filas × 128, por barrido.

**Reducto 51-97 % y 22 %: SE SOSTIENE.** Leído en el [artículo](https://www.cs.princeton.edu/~ravian/publications/reducto_sigcomm20.pdf).

## 3. Redes
**Certificado con energía E: SE SOSTIENE (DEMOSTRADO), con dos correcciones.**
- «Sin cota de E hacen falta las N» necesita que algún haz medido sea positivo. Contraejemplo: N=3, dos lecturas de valor 0; el tercero es válido sin medirlo. Caso degenerado, pero el enunciado no lo excluye.
- La comprobación **no** incluye 2 haces, aunque el informe diga «2 a 4»: el guion salta esos casos. Los 4.678 salen solo de 3 haces (498) y 4 haces (4.180). Tampoco prueba los apartados 3, 4 y 5.

**Cifras de haces medidos: SE SOSTIENEN (MEDIDO, sintético).** Probé cuatro rivales nuevos sin energía, elegidos en calibración. La ventaja de la regla con energía queda en 41 %, 29 % y 23 %, frente al 45/29/23 publicado. Sigue sin probarse una red neuronal, y otra regla podría estrecharla. Es ahorro de medidas, no de energía.

**Cambio de reflectores: SE SOSTIENE.** El 0 de fallos se sigue del teorema. El informe dice claramente que cuesta 34-47 haces; frente al barrido de 64 aún ahorra.

**Fragilidad: SE SOSTIENE.** Coincide con los ficheros. Para el producto pesa más que el teorema: E exacta y haces ortogonales no son lo normal.

**Barrido compartido: SE SOSTIENE** como recuento de la simulación; móviles agrupados al azar en toda la celda.

**Fuentes: SE SOSTIENEN** [los 8/16/32 de 64 haces](https://arxiv.org/html/2404.15326v1) (resumen automático) y [SCAN-BEST](https://arxiv.org/abs/2503.13801v5) (resumen; allí parte de canales por debajo de 6 GHz). **Patentes: SIN COMPROBAR.**

## 4. Almacenamiento
**k+m fragmentos: SE SOSTIENE (DEMOSTRADO).** Da suficiencia y minimalidad, exactas, para «hoy». Es elemental. No es ahorro a igual protección, y el informe lo dice.

**(k+m)/τ: SE SOSTIENE (DEMOSTRADO).** Certifica antigüedad, no salud presente.

**Verificar de golpe es lo peor; topes 36 % y 45 %: SE SOSTIENE (DEMOSTRADO) a primer orden.** Hölder y Jensen están bien aplicados. Matices: con r=2 todos empatan, así que es «ninguno es peor»; los topes no cuentan reparaciones ni calendarios que reaccionan. Idea ya conocida.

**Simulación, 0 de 6: SE SOSTIENE (MEDIDO).** Coincide con `resultados.jsonl`. En los casos 10+4 el periodo quedó en el borde de la rejilla, así que no prueba que el método sea malo; el informe lo avisa.

**27 / 18 / 15 %: la cuenta SE SOSTIENE, la lectura como ahorro tiene un HUECO.**
- Rehice a mano 10+4 (28,0 % sin reparar, menos 1 punto de reparación) y 3 copias (18,35 %).
- La enmienda exigía reproducir **antes** la primera simulación dentro del margen: **falló en 3 de 4 casos**. Luego se hizo otra simulación con las hipótesis del cálculo, y coincidió. Está contado en el informe, pero falta en la afirmación.
- Ese contraste usa 3-9 % de fallos; el régimen del 0,1 % no se simuló.
- No se comprobó que alguien verifique el grupo de golpe. Yo tampoco lo pude confirmar para Ceph. Con discos independientes queda 3,7 % y 5,7 %.
- Sin averías de disco entero ni reconstrucción, que cambian el riesgo dominante.

**Fuentes: Oprea y Juels SE SOSTIENE** ([artículo](https://khoury.northeastern.edu/home/alina/papers/DiskScrubbing.pdf), pasajes: escalonado por regiones de un disco). **Seguridad funcional y auditoría remota: SIN COMPROBAR.**

## 5. Para el producto
1. Lo común y sólido es **certificar bajo hipótesis firmadas**, no ahorrar un porcentaje. Los mínimos demostrados son minimalidad de un modelo de lectura: cambiar lo que el aparato puede leer (sumas, centros, energía) cambia el mínimo.
2. Ficha obligatoria: qué se puede leer, qué se supone, qué basta, por qué no basta menos, y qué pasa si la hipótesis falla.
3. No usar como titulares «16 veces» ni «3.000 de 3.000» (vídeo), «27 %» (almacenamiento) ni «no se llega al 50 %» (buscadores) sin su condición.
4. `nucleo.py`: confirmado leyendo. Con `exacto=True` la condición `puede_parar` no gobierna la parada, y `CORRECCIONES.md` lo recoge. Afecta a cualquier adaptador exacto.

## 6. Mis límites
Muestras pequeñas (60 consultas en el sintético, 700 escenas por caso), exámenes ya vistos y reglas nuevas elegidas por mí tras leer los guiones. No repetí las simulaciones de almacenamiento ni la de vídeo original. No medí tiempo ni energía.

## Reproducir
Desde esta carpeta: `../../turno.sh ./lanza.sh p1.py digitos` (o `decreciente`), igual con `p1_rival.py`, y `p2.py`, `p3.py`, `p4.py`. Salidas: `p*.json` y `salida.txt`. Tope de 29 s de CPU por guion; ninguno lo alcanzó.
