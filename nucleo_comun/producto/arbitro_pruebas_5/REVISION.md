# Revisión: mapa, certificado, arquitectura y venta horizontal (23-12-2026)

## Resultado
**Las demostraciones aguantan bajo sus hipótesis. Ninguno de los cuatro trabajos demuestra ahorro de dinero, energía ni tiempo, y los cuatro lo dicen.** Hay que corregir esto:

1. **Mapa: el 21-34 % depende de dejar fuera un rival habitual.** El método ganador es la prueba de Wald, de 1945. El informe la presenta como «nosotros» y la compara con métodos más simples. Frente a un secuencial por grupos con solo 5 miradas, el ahorro baja al **11-23 %**. Frente a la propia prueba de Wald, es cero por definición.
2. **Certificado: los dos verificadores no coinciden siempre.** Si una lectura se escribe `1.0` en vez de `1`, Python rechaza y JavaScript acepta. Lo aceptado no era falso, pero un formato con dos veredictos no se puede vender así.
3. **Certificado: «0 falsos entre 1.644» impresiona más de lo que prueba.** De esos, 600 son los certificados buenos sin tocar, y todos son problemas de cinco datos. Lo que da la garantía es el teorema.
4. **Mínimo de qué.** El suelo del certificado, el de la hoja y el de preguntas del árbol son tres mínimos distintos. Ninguno es «la mínima información para resolver el problema».
5. **«Lo horizontal es el certificado» es una propuesta de negocio, no un resultado.** Ningún comprador la ha confirmado.

**Entregas.** Los cuatro trabajos traen resultado: en lo que recibí **no hay ningún null**. Los nombres de carpeta engañan: «proporcion» contiene el certificado; «medicion», la arquitectura; «rebote», la venta horizontal. No hay aquí un estudio general del efecto rebote, solo una fórmula, ni medidas de energía en una placa.

## Qué hice
Leí enteros los cuatro informes y sus programas. Repasé las demostraciones a mano y lancé una prueba propia de 15 s, con turno: [criterio previo](CRITERIO.md), [programa](comprueba.py), [resultados](comprueba.json). No repetí las pruebas originales; comparé sus cifras con los archivos guardados. Abrí cinco fuentes con un extractor que resume.

## 1. Mapa

| Afirmación | Veredicto | Motivo |
|---|---|---|
| Ninguna regla ahorra un 40 % frente al mejor rival | Se sostiene | La cota de Wald está bien aplicada. Un rival mejor solo baja el techo. Vale para la media, solo en p₀ y p₁, y con casos independientes. |
| 21-34 % menos casos | Hueco | Las cuentas salen, pero falta el rival por grupos. |
| La regla cumple los dos riesgos del 5 % | Se sostiene | El argumento de las dos secuencias emparejadas es correcto. |
| Orden de sectores (37 %, 64 %, 82 %) | Se sostiene como cálculo | Coincide con el archivo. Son notas de una sola persona: no prueba que el orden sea cierto. |
| El certificado baja la factura si cada unidad se paga aparte | Hueco | Es condición necesaria, no suficiente: hay que restar el coste del certificado y los mínimos de contrato. |
| CELEUS declara un 54-62 % | Se sostiene | Lo confirma el resumen. No nombra a sus rivales, y estima una nota con precisión dada: no es la misma tarea que aceptar o rechazar. No se puede comparar con el 21-34 %. |
| Un cliente pagaría por los dos certificados | Sin comprobar | Conjetura declarada; no hay entrevistas. |

**Rival por grupos (MEDIDO, cálculo exacto, riesgos ≤ 5 %).** Casos esperados en la situación buena / mala:

| Problema | Mejor rival del informe | 5 miradas | Wald cada 25 | Ahorro que queda | Techo de cualquiera frente a 5 miradas |
|---|---:|---:|---:|---:|---:|
| 2 / 5 % | 285 / 258 | 271 / 215 | 222 / 176 | 18 % / 18 % | 19 % / 24 % |
| 10 / 15 % | 342 / 342 | 301 / 275 | 251 / 228 | 17 % / 17 % | 19 % / 21 % |
| 1 / 3 % | 375 / 330 | 333 / 283 | 296 / 218 | 11 % / 23 % | 14 % / 29 % |

Mi criterio para llamar flojo al rival era que quedara menos del 10 % en la mayoría de los casos: **no se cumplió**. Aun así, el titular debe bajar. Probé solo dos tamaños máximos, así que mi rival tampoco está optimizado.

## 2. Certificado (carpeta «proporcion»)

| Afirmación | Veredicto | Motivo |
|---|---|---|
| El suelo L es válido | Se sostiene | Rehíce los tres pasos. Es dualidad débil, conocida, y así lo dice. Exige datos independientes, enteros y sin error. |
| 0 falsos entre 1.644; coinciden 4.966 de 4.966 | Se sostiene en lo probado | No se extiende a cualquier archivo: ver `1.0`. El código no es común, pero el autor sí. |
| 9 de 10 ataques rechazados | Se sostiene | Coincide con la salida. No se probaron ataques de formato. |
| Ventanas: 0,917 de mediana y tope del 19,2 % | Se sostiene | Coincide con el primer intento. El tope vale para esas tres series, y si hay que responder todas las ventanas. |
| Dígitos: 10 % menos píxeles | Se sostiene | Probé otros tres órdenes fijos, elegidos solo con las imágenes de ajuste: gastan 37,3-37,7. El del informe, 37,2, era el mejor. |
| Mínimo de 298 casos | Se sostiene | Con sorteo con repetición y regla sin azar. No contradice los 299 de «rebote»: aquí el lote es finito y el primer riesgo que incumple es algo mayor del 1 %. |
| Certificado mínimo, NP-difícil | Se sostiene | La reducción desde cobertura de conjuntos es correcta. Habla del caso general, no de las ventanas. |
| Enviar solo los valores, sin sobrecoste | Hueco | Vale para las posiciones. Quedan fuera la huella, la firma, la longitud del mensaje y los errores de transmisión. No está probado. |
| El suelo coincide siempre con el mínimo en ventanas | Sin comprobar | Conjetura. Busqué contraejemplos en 1.364 series de hasta 16 datos: ninguno. No es una demostración. |

**Arreglo:** fijar una escritura única de los números y rechazar todo lo demás en ambos verificadores.

## 3. Arquitectura (carpeta «medicion»)

| Afirmación | Veredicto | Motivo |
|---|---|---|
| 480 bytes; 576 con auditoría; 17 de RAM | Se sostiene | Coincide con la salida. Es un objeto sin enlazar, y a los 17 bytes hay que sumar rasgos y pila. Para documentos no cabe la aplicación, porque los rasgos necesitan los textos. |
| −47 % y −92 % de memoria | Hueco | La copia literal es un rival flojo. Falta emlearn, el rival habitual, y el informe lo reconoce. |
| Mínimo exacto por hoja | Se sostiene | Es por hoja y para cualquier subconjunto de acciones. En documentos están siempre las dos o ninguna, y basta menos. No es el mínimo de la tabla entera. |
| 84 preguntas bastan; hacen falta 70 | Se sostiene | La cota es correcta. El árbol reducido usa justo 70 umbrales distintos: lo que falta por aclarar son las 14 repeticiones. |
| La auditoría entera no avisa antes | Se sostiene | El redondeo va en la dirección segura. Hay un defecto: tras unos 6 millones de aciertos, un contador llega al fondo y queda mudo para siempre. |
| Riesgo del 1,93 % en 708 casos | Se sostiene, con reserva | La cuenta sale y las dos formas del árbol son equivalentes en enteros. Pero se añadió tras ver resultados y reutiliza los mismos 708 casos. Falta confirmarlo con casos nuevos. |
| Votos: de 172 recuentos a 97 estados | Se sostiene | Pasa de 8 a 7 bits. Solo con 4 opciones y 12 votos. |

Lo más útil es el resultado incómodo: una regla de 24 bytes gasta menos tokens que la tabla, aunque falla un 2,14 % y no cumple el 2 %.

## 4. Venta horizontal (carpeta «rebote»)

| Afirmación | Veredicto | Motivo |
|---|---|---|
| 299 casos por aparato: bastan y hacen falta | Se sostiene | «Hacen falta» solo si se exige aprobar siempre que no haya fallos y nada une a los aparatos. Es la regla del tres, conocida. Con una hipótesis que los una podrían bastar menos. |
| La media no protege a uno concreto | Se sostiene | Álgebra elemental. |
| 1 de 5 incumple; 1 de 6 ahorra un 20 % | Se sostiene | Coincide con el archivo: 5,5 % de media y 11 pérdidas en 30. Aparatos simulados y particiones que comparten imágenes. |
| Fidelidad no es acierto (41,7 %) | Se sostiene | Ese certificado lee 62,4 de 64 píxeles: casi no para antes. |
| Las capas neutrales acaban absorbidas | Hueco | Los cierres de Granulate (octubre de 2024) y DeepSparse (junio de 2025) son ciertos. «Suelen» no se deduce de casos escogidos. |
| Ley de ciberresiliencia: 24 h desde el 11-09-2026 | Se sostiene en lo principal | Confirmado en la Comisión. También obliga a avisar de incidentes graves, que la afirmación omite. No verifiqué la fecha de 2027 para lo principal. |

La tabla de meses para ver el ahorro usa un contraste de una sola cola y no lo dice. Con dos colas harían falta más meses.

## Qué se puede decir hoy al dueño
- **Sí:** se puede entregar un certificado de que unas lecturas bastan, junto con un suelo que nadie puede bajar, para sumas con umbral. Otro programa lo comprueba.
- **Sí:** la parte que decide cabe en un chip pequeño.
- **No:** «es el mínimo». No se alcanzó en ninguna de las 9 series ni de las 150 imágenes.
- **No:** un certificado estadístico único para todos los aparatos.
- **No:** el 50 % en el 60-70 % de los sistemas. Nada de lo revisado lo apoya.

## No comprobado
Fuentes no abiertas (termostatos, Dolby, OctoAI, Microsoft, MLPerf, NIST y otras); emlearn; tamaño en una placa real; la repetición de ventanas; las cifras que el mapa toma de otros informes.

## Fuentes abiertas
[CELEUS](https://arxiv.org/abs/2606.20820) y [evaluación secuencial](https://arxiv.org/abs/2607.17409) (solo resúmenes) · [Granulate](https://en.globes.co.il/en/article-intel-closes-granulate-lays-off-dozens-1001492599) · [DeepSparse](https://github.com/neuralmagic/deepsparse) · [Comisión Europea](https://digital-strategy.ec.europa.eu/en/policies/cra-reporting)
