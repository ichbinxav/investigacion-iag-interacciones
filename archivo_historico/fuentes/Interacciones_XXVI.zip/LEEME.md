# Interacciones XXVI
Consultar Interacciones_XXVI.md. Versión de investigación. Requiere Python 3.12 y los paquetes de requirements.txt. Se incluyen las entradas archivadas en XXV y la comparativa anterior en code/general.csv. Las series de UCR se conservan con sus documentos originales. No se han realizado ensayos industriales.

Desde code, ejecutar por orden python ejecutar.py, python cascada.py, python raros.py, python raros2.py, python stress.py, python exacto.py y python resumen.py. Los resultados detallados se incluyen en CSV. El ajuste y la optimización entera pueden tardar varios minutos. Ejecutar en copia para conservar los originales.

La interfaz para nuevas matrices está en interacciones.py. Cada fila es un caso, cada columna una variable numérica, con el mismo diseño en ajuste, calibración y prueba. Se requiere un lector de valores individuales con índices desde cero. Para una fila x se puede simular con x.__getitem__.

```python
from interacciones import Interacciones
m = Interacciones(ajuste, calibracion, percentil=.90, inicio=2)
r = m.medir(lector)
print(m.estructura, r["indices"], r["decision"])
```

La función trabaja con valores exactos. La simulación de ruido con posibilidad de abstención se implementa en stress.py para el modelo simple. El programa de catálogos es independiente. El campo minimo de resultados.csv vale −1 cuando no se evaluó o no se cumplía el supuesto. No representa una cantidad de lecturas. El campo completo de cascada.csv identifica la recuperación por contradicción. Para contar todos los casos que agotaron las variables, comprobar lecturas == n.
Para repetir la comprobación de agua ejecutar python ventanas.py en code. Los resultados heredados de XX están en referenciaXX.csv.
