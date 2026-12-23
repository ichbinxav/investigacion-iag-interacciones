# LII · Óptica de Glasgow

**Hallazgo exploratorio.** Con dos calibraciones de fondo nulo y fluctuación 0 y 0,4 se pueden identificar retrospectivamente doce paradas que ahorrarían 37.760 segundos de exposición después de calibrar. Las doce parejas alternativas de LI degradan al menos una condición con esa misma regla. La validación en patrones adicionales consume más tiempo y tampoco resuelve la transferencia. Falta un ensayo prospectivo en objetos nuevos.

## Fuente y reproducción

Se reutilizan los [datos físicos de Glasgow](https://researchdata.gla.ac.uk/1215/) y el tiempo publicado de [un segundo por exposición](https://pure.strath.ac.uk/ws/portalfiles/portal/216504664/Johnson-etal-OC-2022-Single-pixel-imaging-with-heralded-single-photons.pdf). Es una simulación retrospectiva de decisiones sobre lecturas reales de un solo objeto. No hay defectos nuevos observados, ni mediciones de potencia ni facturas.

Desde este directorio, con Python 3.12 y las dependencias de requirements.txt ejecutar

```bash
curl -fsSL https://researchdata.gla.ac.uk/1215/2/Dataset_1215.zip -o photons.zip
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py photons.zip
```

El lector comprueba el SHA-256 del archivo. De los 991 CSV una clave repetida conserva su último valor por orden alfabético, como en LI. Se ordenan 99 condiciones por fondo y fluctuación. Las 25 de índice múltiplo de cuatro desde cero son el reservorio de calibración. Las otras 74 constituyen la comparación principal de LI. Las 23 últimas del reservorio solo se evalúan de forma suplementaria en las máscaras low1 y low2 que no las emplean. Ya se habían usado en versiones anteriores. El replay de cada fila de summary.csv descuenta de nuevo toda su calibración. No sumar los tiempos de escenarios distintos.

En masks.csv figuran las calibraciones y códigos. LI25 usa las 25 condiciones. LI01 a LI12 emparejan las de índices j y j+12 dentro del reservorio con j de 0 a 11. low1 usa la primera, low2 las dos primeras. Los dos canales simultáneos se reconstruyen por separado con la misma máscara y diez repeticiones. La selección por potencia de LI toma los 56 coeficientes con mayor energía relativa media de calibración, excluyendo DC. Todas las selecciones cumplen la distancia mínima 9. Por tanto imponer la restricción no mejora la selección por potencia. Se aplica variación total con el mismo peso de LI, 0,65 veces la raíz de la suma de las varianzas estimadas de las medias. Se compara el RMSE respecto a la referencia después de estandarizar imagen y referencia de forma separada. Una parada falla si aumenta mínimamente el RMSE en cualquier canal frente al procesado de los 256 coeficientes del mismo lote. No hay prueba aquí de fidelidad de intensidad absoluta.

## Regla de decisión y auditoría

Se mide en primer lugar la máscara de 56 coeficientes. Sea R el mínimo entre canales de la suma de varianzas estimadas de las medias dividida por la energía observada de las medias. Estos valores se obtienen solo con la información parcial.

- LI se detiene si R supera el máximo de calibración que dio peor calidad en algún canal. El umbral es −1 si no se observó deterioro. Este método usa la referencia óptica en calibración. Always se detiene en todos los casos.
- Band se detiene cuando 0,1 < R < 0,5. En las observaciones extremas suele haber estructura útil omitida o ruido tan elevado que la reconstrucción es inestable. Los umbrales se escogieron **después** de inspeccionar los resultados de la comparación principal en low1. El objeto y las condiciones se comparten con low2. Solo los cálculos por lote son causales. La selección del método tiene sesgo retrospectivo.
- Audit32 comprueba 32 patrones sin solapamiento elegidos uniformemente sin reposición de los 199 restantes distintos de DC con semilla 52. Para cada patrón se calcula D = 2v − μ², con μ la media de diez repeticiones y v la varianza muestral dividida entre diez. Con repeticiones independientes de media fija, E[D] es varianza de la media menos señal al cuadrado. En el caso lineal sin normalización y sin variación total representa la diferencia de riesgo cuadrático entre incluir esa observación y sustituirla por cero. Se exige en ambos canales que la media de D supere dos veces su desviación típica muestral dividida entre la raíz del número de patrones. El criterio es heurístico. No existe aquí una prueba de independencia instrumental ni un nivel de confianza nominal para el RMSE final. También se exploraron márgenes 0 a 3 en pasos de 0,5 salvo 0,5.
- Band16, band32 y band64 añaden ese requisito a la banda. Las lecturas de auditoría no modifican la imagen candidata en caso de parada. Si se sigue midiendo se aprovecha todo lo ya leído. Si la banda falla antes, se completa directamente. En seeds.csv se varía la semilla de la comprobación de 32, restringida a las doce condiciones admitidas por la banda de low2. Las cien semillas producen entre 6 y 12 paradas y no equivalen a otras cien escenas.

## Saldo de exposición

La adquisición completa emplea 5.120 exposiciones por condición, con diez repeticiones y dos patrones por coeficiente. Se carga un lote completo por condición de calibración. Se calcula el saldo en segundos como 5.120 por número de condiciones evaluadas, menos exposiciones de la política, menos 5.120 por número de calibraciones. Los contadores excluyen pausas del equipo, cambios de máscara, referencia óptica, consumo eléctrico, cálculo, repetición por fallos y coste de integración.

| Dos calibraciones low2, 74 lotes | Paradas | Fallos | Saldo proyectado en segundos | Reducción |
|---|---:|---:|---:|---:|
| LI | 73 | 42 | 281.760 | 74,37 % |
| Siempre detener | 74 | 43 | 285.760 | 75,42 % |
| Audit32 | 23 | 6 | 67.040 | 17,69 % |
| Band | 12 | 0 | 37.760 | 9,97 % |
| Band16 | 7 | 0 | 15.520 | 4,10 % |
| Band32 | 7 | 0 | 13.280 | 3,51 % |
| Band64 | 12 | 0 | 22.400 | 5,91 % |

El saldo descuenta la calibración, pero no penaliza la pérdida de calidad. La banda low2 reduce el RMSE medio de 0,76552 a 0,74596 en el canal 0 y de 0,59988 a 0,58559 en el canal 1. En las 23 condiciones suplementarias produce 4 paradas y cero fallos. La banda low1 consigue 10 paradas en 74 con cero fallos y un saldo del 9,21 %. Con todas las calibraciones se consiguen 10 paradas y cero fallos, pero se consume un 23,23 % más.

En las doce parejas originales de LI la regla LI reproduce 227 fallos en 429 paradas. Band obtiene 56 de 130 y band32, 32 de 80. Las mismas 74 condiciones se usan doce veces. El riesgo de fallo de la banda para otros objetos queda desconocido. Incluso si las doce paradas buenas fueran independientes y el protocolo fijado de antemano, con cero errores el límite unilateral binomial al 95 % sería 1 − 0,05^(1/12), aproximadamente 22,1 %. Ninguna ventaja frente a seleccionar por potencia y aplicar la misma regla ha quedado acreditada.

El CSV results.csv separa las pérdidas parciales hipotéticas de las salidas efectivas. La columna failure se activa exclusivamente en una parada con deterioro. Las columnas de tiempo en microsegundos miden solo cálculos de puntuaciones. En masks.csv cpu_s usa un reloj de tiempo transcurrido para calcular la selección y la distancia. Los tiempos pueden cambiar con la máquina.
