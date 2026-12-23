# LII · Banco externo de fotónica CAVE

| Afirmación | Evidencia y límites |
|---|---|
| Error global del cubo ≤1 % de escala en 29 escenas usando siempre 21 bandas | Observado con una extracción concreta. El error por banda supera ese umbral en 20 escenas. |
| La verificación de cinco bandas evita todo error local | Refutada en 12 de las 17 paradas anticipadas del ensayo. |
| Decisión de inspección idéntica a la obtenida con todas las bandas | Demostrada por recuento en un problema más limitado y verificada. Un orden convencional puede ganar. |
| Ahorro de dinero o tiempos de exposición | Sin demostrar. Las bandas pueden requerir tiempos distintos. |

## Capturas e independencia

El [archivo CAVE](https://cave.cs.columbia.edu/repository/Multispectral) de Columbia reúne escenas físicas adquiridas con una cámara CCD refrigerada y filtro sintonizable VariSpec, de 400 a 700 nm cada 10 nm. Lo documentan [Yasuma y cols., p. 27 del PDF](https://cave.cs.columbia.edu/Statics/publications/pdfs/Yasuma_TR08.pdf). Se recuperaron los 30 ZIP individuales distintos que enlazaban las cinco páginas de categorías del sitio. Se excluyó watercolors_ms.zip porque sus PNG eran RGBA de ocho bits, fuera de la especificación. Quedan 29 escenas de 512 × 512 y 31 bandas de 16 bits. Las bandas archivadas son los datos de referencia. Se reanaliza el archivo, sin control del equipo, sin acceso a su ruido de verdad ni observaciones físicas nuevas. Es otro instrumento respecto a Glasgow. No se transfiere un modelo ajustado en Glasgow ni se prueba la misma arquitectura de máscaras.

El protocolo interno se escribió durante la descarga antes de calcular las métricas. Carece de registro externo. Los criterios son ilustrativos, sin validación de un comprador. No se usó ningún objeto para ajustar ni entrenar. Se cuenta una banda archivada por adquisición nominal y ninguna adquisición adicional de calibración del algoritmo. El archivo puede incorporar procesos de calibración del equipo. No se conocen los tiempos ni los costes marginales de capturar cada banda. Un orden distinto podría cambiar los resultados en hardware.

## Reconstrucción

Se predicen las 15 bandas impares por promedio de sus vecinas pares. Se comprueban cinco bandas elegidas uniformemente sin reposición y se incorporan a la salida. Si alguna comprobación supera un RMSE de 0,01 se completa la adquisición hasta 31. Los datos se dividen por 65.535. El error global es la raíz del promedio de errores cuadráticos sobre todos los píxeles y bandas. El criterio por banda usa la raíz del promedio por píxel en cada banda, tomando el peor caso. La referencia completa es el archivo original, por lo que su error es cero por definición. El 1 % corresponde a tolerancia de error en intensidad y se distingue del riesgo de una parada incorrecta.

| Política | Bandas | Reducción | RMSE global medio | Escenas fuera de tolerancia global | Escenas con alguna banda fuera |
|---|---:|---:|---:|---:|---:|
| Fija 16 | 464 | 48,39 % | 0,005114 | 1 | 24 |
| Fija 21 | 609 | 32,26 % | 0,004175 | 0 | 20 |
| Control 16 + 5, completar si falla | 729 | 18,91 % | 0,002227 | 0 | 12 |
| Completa | 899 | 0 % | 0 | 0 | 0 |

La regla automática paró en 17 escenas. Solo cinco de esas paradas cumplieron la tolerancia por banda. Las 12 adquisiciones completadas reprodujeron el archivo exactamente. Ninguna de las paradas anticipadas fue idéntica al archivo.

**Comprobación independiente de la semilla.** Si hay b bandas mal predichas entre las 15 y las cinco elegidas no incluyen ninguna de las malas, la regla para. Existen C(15−b,5) muestras favorables entre C(15,5) posibles. Si b es positivo, esa misma probabilidad es el riesgo conjunto de parar y omitir alguna banda mala. La suma sobre escenas da 15,29 paradas y 10,29 paradas erróneas en esperanza por orden aleatorio. Con una única banda mala, la probabilidad de omitirla vale 10/15. Si se verifican v bandas, vale (15−v)/15. Para bajarla del 1 % en ese caso se necesitan las 15 dentro de esta regla. No hay certificado universal de calidad de cada banda a menor coste sin hipótesis nuevas. Los recuentos de bandas malas se calculan después del ensayo y jamás eligen la parada.

## Inspección binaria

Una segunda pregunta, de alcance más limitado, pide saber si al menos dos bandas tienen cada una 2.622 o más píxeles que alcanzan un umbral de intensidad. Esto equivale a ≥1 % del área. Cada respuesta positiva se certifica con dos bandas válidas y cada negativa con 30 que no alcanzan el criterio. Con menos de dos válidas y menos de 30 inválidas, los resultados desconocidos permiten ambas decisiones si las bandas son arbitrarias. Por tanto el criterio es necesario y suficiente en ese modelo. Esta decisión se verifica contra las 31 bandas. La demostración se refiere al archivo y no protege frente a valores corruptos. No identifica anomalías industriales etiquetadas.

| Umbral de intensidad | Escenas positivas | Centro hacia extremos | Ascendente | Descendente | Aleatorio esperado | Mínimo retrospectivo |
|---|---:|---:|---:|---:|---:|---:|
| 25 % | 29 | 58 | 94 | 58 | 61,54 | 58 |
| 50 % | 25 | 288 | 363 | 197 | 241,47 | 170 |
| 75 % | 11 | 641 | 664 | 637 | 609,83 | 562 |

Todos los órdenes mantuvieron la decisión exacta. Cada fila costaría 899 bandas completas. Las tres preguntas se ensayan por separado. No sumar sus ahorros. Para una escena con h bandas positivas, el coste aleatorio esperado es 2×32/(h+1) cuando h≥2, o 30×32/(32−h) cuando h≤1. Se deduce dividiendo las posiciones en los espaciados simétricos de una muestra sin reemplazo. El mínimo retrospectivo conoce qué bandas convienen y no es una política ejecutable. El orden simple desde 700 nm redujo el coste nominal un 78,09 % al umbral intermedio. A 75 % de umbral, el orden aleatorio en esperanza superó a los tres órdenes fijos. No se demuestra una ventaja exclusiva de Interacciones.

## Reproducción

Desde el directorio que contiene cave.py, usar Python 3.12 con numpy 2.3.5 y Pillow 13.0.0. Se necesitan unos 365 MB de descargas. Los ZIP originales permanecen en la web del autor. No se redistribuyen aquí.

```bash
mkdir -p zips
while read -r url; do curl -fSL --retry 2 "$url" -o "zips/${url##*/}"; done < urls.txt
(cd zips && sha256sum -c ../archivos.sha256)
sha256sum -c protocolo.sha256
python cave.py zips
```

reconstruction.csv guarda las métricas de reconstrucción, checks.csv el muestreo y las probabilidades, inspection.csv los costes y decisiones, report.log el resumen de ejecución. La semilla 52 solo reproduce la comparación. Los datos originales se cargan en memoria para el ensayo retrospectivo. Las decisiones solo reciben las lecturas parciales a través de la función acquire.
