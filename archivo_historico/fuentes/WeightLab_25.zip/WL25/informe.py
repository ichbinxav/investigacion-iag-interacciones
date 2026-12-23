import json
from pathlib import Path
r=json.load(open('audit.json'));k=min(r,key=lambda a:r[a][0]);v=r[k];w=max(r,key=lambda a:r[a][6]);c=json.load(open('controls.json'))
text=f"""# WeightLab 25 · Resultados

La meta de 2,5 bits con un aumento de perplejidad inferior al 2 % frente a un control fuerte de cuatro bits sigue abierta. Los dos bancos miden magnitudes distintas y no se combinan.

## Qwen2.5-7B-Instruct · solo 1.024 filas de salida

Se evaluaron 504 posiciones sobre activaciones guardadas. Se usan las mismas filas y posiciones para todos los métodos. Una reducción positiva indica menor error frente a 16 patrones y escalas recortadas. El MSE es error cuadrático medio de puntuaciones. La KL compara distribuciones restringidas. Top-1 es coincidencia con el máximo BF16 dentro de estas filas.

| Patrones y ajuste | Bits por peso | MSE | Reducción | KL | Top-1 /504 |
|---|---:|---:|---:|---:|---:|
"""
for name,z in r.items():
 text+=f"| {name.replace('_swap0.5',' inicial').replace('_log',' log')} | {z[-1]:.5f} | {z[0]:.6f} | {z[1]:.2%} | {z[5]:.5f} | {int(z[6])} |\n"
for name,z in c.items():
 text+=f"| Fijo {name} bits | {z['bpw']:.5f} | {z['mse']:.6f} | {1-z['mse']/r['16_swap0.5'][0]:.2%} | {z['kl']:.5f} | {z['top']} |\n"
text+=f"""
El menor MSE mixto corresponde a {k}. Su reducción es del {v[1]:.2%} con intervalo descriptivo de {v[2]:.2%} a {v[3]:.2%}. Gana en {int(v[4])} de 21 ventanas. Al excluir la ventana con solapamiento, la reducción queda en {v[9]:.2%}. Frente al control de 16 gana {int(v[7])} coincidencias y pierde {int(v[8])}. El máximo de coincidencias mixtas corresponde a {w} con {int(r[w][6])}. La búsqueda y las mediciones son exploratorias, la selección se hace entre resultados observados.

## Pythia-70M · modelo completo

| Variante | Bits físicos por peso | Perplejidad | Frente a safe |
|---|---:|---:|---:|
| Control local safe | 3,92072 | 114,856 | Referencia |
| Histórico negative | 2,49397 | 121,978 | +6,20 % |
| Histórico más sesgo de salida | 2,49969 | 121,927 | +6,16 % |
| Histórico más ajuste de estados | 2,49956 | 122,181 | +6,38 % |
| Recodificación simple plain | 2,29096 | 190,664 | +66,00 % aprox. |
| Recodificación corregida joint | 2,49196 | 149,752 | +30,38 % |
| Joint más ajuste de estados | 2,49754 | 148,530 | +29,32 % |

Se evaluaron 8.064 predicciones en 63 ventanas. La corrección de rango 18 mejora plain en las 63 ventanas, reduce un 21,46 % la perplejidad y cuesta 1.769.470 bytes adicionales incluyendo la variación de índice. Recupera 351 aciertos y pierde 186 respecto a plain. Frente al histórico negative pierde en las 63 ventanas de perplejidad, gana 154 aciertos y pierde 341. Al excluir dos ventanas por solapamiento se mantiene el orden de los controles y variantes principales. La transformación final de rango 24 mejora joint otro 0,82 % pero no resuelve el deterioro.

El sesgo de salida histórico se eligió en desarrollo. Reduce la perplejidad de prueba un 0,041 %, con intervalo descriptivo para el cambio de −0,469 % a +0,378 %. Solo gana 30 ventanas. No hay evidencia sólida para añadir esa complejidad. Para acercarse al objetivo la perplejidad debería bajar de 117,153 en este banco. Hold ya fue empleado en estudios anteriores y se necesitaría una réplica nueva.

## Decisión

Mantener el histórico como referencia de tamaño reducido y evitar recomprimir pesos previamente deteriorados como ruta principal. Validar desde BF16 en un conjunto nuevo, congelar las variantes antes de abrir la prueba y comparar a igual tamaño. No se ha ejecutado Qwen completo, ni medido consumo eléctrico, rendimiento en GPU o ventaja frente a un sistema externo. Los tiempos locales se obtuvieron con actividades concurrentes y se incluyen solo para trazabilidad.
"""
Path('RESULTADOS.md').write_text(text)
