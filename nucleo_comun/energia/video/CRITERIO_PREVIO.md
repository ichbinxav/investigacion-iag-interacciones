# Criterio escrito antes de medir (23-12-2026)
Pregunta: ¿cuántos fotogramas hay que analizar de verdad si solo se repite el análisis cuando la imagen cambia, leyendo 1 de cada 4 o 1 de cada 16 píxeles para decidirlo?

- Datos sintéticos: fondos de las dos fotos de scikit-learn, dígitos reales que aparecen, se mueven y se van, ruido y deriva de luz. Clips de 60 fotogramas. Tres ritmos de actividad.
- Referencia: una red pequeña ejecutada en todos los fotogramas. Fallo de un fotograma: respuesta distinta de la referencia. Fallo de un clip: más del 5 % de sus fotogramas fallan.
- Garantía pedida: como mucho el 5 % de los clips fallan, con 95 % de confianza por familia (Clopper-Pearson, umbrales probados del más prudente al más atrevido, parada en el primero que no pasa).
- Reparto: clips de entrenar la red, de calibrar y de examen, separados. El examen no elige nada.
- Rivales: analizar todo; 1 de cada k (k ajustado con la misma garantía); diferencia media de toda la imagen (ajustada igual).
- ÉXITO: con actividad baja y media, la variante de 1/4 analiza al menos un 50 % menos fotogramas que el MEJOR rival, y los clips fallidos del examen no pasan del 5 %.
- ÉXITO PARCIAL: iguala (±5 %) al mejor rival leyendo menos píxeles.
- FRACASO: lo demás. Se informa también de la actividad alta y de un examen con condiciones cambiadas (más ruido y menos contraste).
- Nada de esto mide vatios.

Enmienda tras el ensayo técnico de 8 clips (no permite certificar nada, así que no enseñó qué método gana): la red de referencia solo acertaba el 35,5 %, inútil como referencia. El objeto pasa a moverse solo por la zona central y la red mira esa zona. 150 clips de calibrar y 150 de examen por ritmo. Lo demás no cambia.
Segunda enmienda (otro ensayo de 10 clips, tampoco certifica nada): la red acertaba el 67 %. Se oscurece el fondo (0,35 en vez de 0,6) y se entrena más. Con el acierto que salga se mide, sin más cambios.
