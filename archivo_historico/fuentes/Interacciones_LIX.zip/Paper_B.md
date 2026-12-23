# B · Sistemas Walsh bajo borrados

Borrador confidencial con asistencia de IA. Se separan dos problemas de distinta dimensión.

## 27 puntos en dimensión ocho

El criterio de nueve acuerdos y nueve desacuerdos entre cada par de columnas equivale a pesos 9..m−9 para los 255 caracteres no constantes. El producto de columnas es el carácter de su diferencia y todo carácter no trivial aparece así. Se comprobó el testigo de 27 puntos distintos, con pesos de 9 a 18. El límite inferior histórico de 26 depende de las tablas de códigos lineales enlazadas en LIV/Walsh.md. La condición de incluir la palabra de unos y no repetir puntos importa.

El archivo de LIV es internamente discordante. Su texto deja dos ramas abiertas pero sus registros new4, new6 y new8 contienen NO. LIX repitió fast.cpp con 90 s por rama en paralelo. Solo 4 terminó dentro de ese límite y coincide. No se considera demostrado independientemente el mínimo 27. La reducción a tres ramas usa nueve puntos en el hiperplano menor, con una única relación par de tamaño 4, 6 u 8. Para auditar la exhaustividad habría que verificar la poda o producir un certificado independiente de imposibilidad. No equiparar archivos vacíos con respuestas negativas.

## Fenómeno espectral local

Para las 48 filas de certify.py, tres bases Walsh con modulaciones cuadráticas en 16 dimensiones, F transpuesta por F es 48I. Entre bases los productos internos valen ±4. Al borrar ocho filas R queda G. El menor autovalor de GᵀG es 48 menos el máximo de RRᵀ. Este último Gram es 16I+4D, siendo D una adyacencia tripartita con signos. Tomar módulos en el cociente de Rayleigh da como cota superior la versión positiva. Para tamaños x,y,z de suma ocho los autovalores no nulos proceden de vectores constantes sobre cada parte y satisfacen t³−(xy+xz+yz)t−2xyz=0. Los dos coeficientes simétricos se maximizan al equilibrar tamaños en 3,3,2, pues trasladar una unidad de la mayor a la menor si difieren en dos o más aumenta la suma de productos y no disminuye el producto. La raíz mayor es (3+√57)/2. Las filas 0,1,2,28,29,30,36,37 con signos +,−,−,+,−,−,+,− alcanzan la cota. El extremo es 26−2√57. spectral.log reproduce el verificador heredado.

Esto controla sumas por clase módulo 16. Cambios opuestos en la misma clase pueden cancelarse. No demuestra detección universal de 15 cambios arbitrarios. La vía editorial sugerida es consultar a expertos en marcos como Dustin Mixon y examinar Linear Algebra and its Applications. Antes falta revisar las construcciones de bases mutuamente insesgadas y la prioridad del extremo. No se ha remitido el trabajo.
