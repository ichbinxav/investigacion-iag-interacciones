# Cota de detección de cambios locales bajo borrado de ocho filas en tres bases reales

Borrador interno sin revisión externa. La contribución candidata es un cálculo finito verificable y la aplicación de un desplazamiento al convertir medidas firmadas en binarias. No se reivindica prioridad mundial.

## Resumen

Para una matriz concreta de 56 filas que agrupa 256 entradas en 16 clases estudiamos el test de más de cuatro lecturas superiores al límite de ruido. Con cuatro averías arbitrarias y norma del cambio superior a 8,818 veces el error residual máximo, el test siempre detecta si ningún par de cambios ocupa la misma clase. La cota anterior era 11,619. Determinamos además el mínimo espectral exacto de las submatrices del bloque firmado. No determinamos el radio minimax binario exacto.

## Antecedentes

Los marcos resistentes a borrados tienen literatura previa, por ejemplo [Fickus y Mixon](https://arxiv.org/abs/1202.4525). La comparación de Gram por módulos y la identidad de inversión son herramientas estándar. La revisión debe establecer si esta especialización y el testigo concreto aportan novedad. Para la definición completa de las modulaciones, véanse L/Teoria_L.md y spectral/certify.py en el paquete.

# LIII · Ajuste de la constante local

Se conserva la matriz de L en localized.py. Se demuestra el valor exacto para el problema espectral y una cota suficiente mejor para el detector binario. No se afirma novedad ni optimalidad del radio de detección. Ejecutar python certify.py con Python 3.12 y aserciones habilitadas. El verificador usa solo enteros y fracciones en sus comparaciones, y muestra ejemplos decimales.

## Modelo

u reúne las 16 sumas de cambios por clase módulo 16. Para trasladar el resultado a la norma del cambio original hay que garantizar a lo sumo un cambio por clase. Sea F el apilamiento de las tres bases Walsh con modulaciones cuadráticas de L. Su primera columna vale uno. La matriz binaria consta de (1+F)/2 y ocho copias adicionales de la suma total. La primera fila de F es constante y aporta la novena suma total. Fuera de hasta cuatro residuos corruptos arbitrarios se supone error diferencial ≤ε por suma. 

Si la regla de alarma de L calla, a lo sumo cuatro residuos superan ε en módulo. Tras excluir estas filas y las cuatro posiblemente corruptas quedan respuestas ideales de módulo ≤2ε. Queda una suma total válida y al menos 40 de las 48 primeras medidas válidas. Este mismo argumento funciona para la diferencia entre dos soluciones compatibles, excluyendo ambas listas de averías. Se eligen exactamente 40 filas válidas de F y se llaman G. Las restantes ocho se llaman R.

## Extremo espectral exacto

FᵀF=48I. El Gram de R es 16I+4D, donde D es la adyacencia con signos de un grafo tripartito completo de tamaños x,y,z y x+y+z=8. Lo verifica el script a partir de las 48 filas. La forma cuadrática de D se acota superiormente sustituyendo vector y entradas por sus módulos. La adyacencia sin signos tiene rango a lo sumo tres, actúa sobre vectores constantes por parte y sus autovalores no nulos satisfacen

    t³ − (xy+xz+yz)t − 2xyz = 0.

En efecto, la matriz reducida tiene diagonal nula y entrada fuera de diagonal igual al tamaño de la parte de llegada. La fórmula incluye partes vacías añadiendo ceros. Sobre las 45 ternas, xy+xz+yz ≤21 y xyz ≤18. En t positivo esto limita la raíz mayor por la de t³−21t−36=(t+3)(t²−3t−12), igual a (3+√57)/2. Con filas 0,1,2,28,29,30,36,37 en numeración desde cero y signos +,−,−,+,−,−,+,−, se obtienen todas las entradas entre partes positivas al conjugar por la diagonal de signos. Este caso alcanza el máximo. Por igualdad de espectros no nulos de RᵀR y RRᵀ, el mínimo sobre todos los borrados de ocho filas del menor autovalor de M=GᵀG es exactamente

    λ = 48 − 16 − 4(3+√57)/2 = 26 − 2√57 ≈ 10,900331129.

Aplicar solo esta mejora a la prueba de L da √(1440/λ) ≈ 11,493741. Hace falta aprovechar la estructura binaria para bajar de 11,49.

## Segunda mejora mediante el desplazamiento común

Sea t la suma de u y e el primer vector canónico. Entonces |t|≤2ε y para w=u+te se tiene ‖Gw‖∞≤4ε, porque cada entrada es el doble de la lectura binaria ideal. Así wᵀMw≤640ε². La desigualdad triangular ya da ‖u‖₂≤(2+√(640/λ))ε.

Para mejorarla fijamos a=103/1000, H=aM−I definida positiva. Al desarrollar ‖w−te‖², y usar (w+tH⁻¹e)ᵀH(w+tH⁻¹e)≥0, resulta

    ‖u‖₂² ≤ a wᵀMw + t²(1+eᵀH⁻¹e).

Con h=48a−1, H=hI−aRᵀR. Por multiplicación directa

    H⁻¹ = [I + aRᵀ(hI−aRRᵀ)⁻¹R]/h.

El menor autovalor del paréntesis que se invierte es al menos aλ−1 y ‖Re‖²=8. Por tanto

    ‖u‖₂² ≤ [640a + 4 + 4(1+8a/(aλ−1))/(48a−1)] ε².

Incluso al reemplazar λ por 10,9003, estrictamente menor, el coeficiente racional queda por debajo de 8,818². Resulta suficiente ‖u‖₂>8,818 ε para detectar. No cambia el número de adquisiciones. La mejora relativa del umbral suficiente es aproximadamente 24,1 %. No se garantiza descubrir dos cambios opuestos en la misma clase.

## Límites

El testigo u=(3,1,−1,−1,−1,1,−1,1,1,−1,−1,1,−1,−1,−1,−1) tiene norma √24. Con ε=1 todas sus respuestas binarias ideales tienen módulo ≤2. La mitad de cada respuesta es compatible tanto con cero como con u bajo errores acotados, sin averías. Para hasta 16 cambios distintos en una ventana de 16 posiciones, la constante óptima queda pues entre √24 y 8,818. Para soporte ≤15 se puede usar un testigo más débil (+2,−2,0,…), de norma √8. El caso extremo espectral no demuestra que se alcance la cota binaria.

## Extensión

Para b bases mutuamente insesgadas de dimensión d, entradas ±1 y primera columna constante, apilar en F y usar suficientes copias del total para disponer de al menos 2f+1, contando las ya presentes. Al quitar r=2f filas, se tiene λ≥(b−1)d−√d ρ, donde ρ es el máximo radio de la adyacencia multipartita sin signos sobre particiones de r en b partes de tamaño ≤d. Se deduce igual que arriba por módulos. Si este límite es positivo, el argumento del cuadrado completo vale con 640 sustituido por 16(bd−r), 48 por bd y 8 por r, usando a>1/λ. La igualdad espectral requiere que exista un patrón de signos que alcance el máximo y no se presume.

## Replicación y discusión
El verificador situado en spectral comprueba los productos entre bases, las particiones, los signos extremos y las comparaciones racionales. La prueba es analítica con testigos verificados por ordenador. No se midió ruido físico nuevo. Sin la restricción espacial, las posiciones 0 y 16 con cambios opuestos se cancelan. La cota no certifica el soporte completo. El material se produjo con asistencia de modelos de IA en el diseño, cálculo, ejecución y redacción. Se requiere comprobación humana de cada paso y de la atribución antes de someterlo.
