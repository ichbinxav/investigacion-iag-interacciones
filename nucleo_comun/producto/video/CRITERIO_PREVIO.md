# Criterio escrito antes de medir (23-12-2026)
Decisión: «¿ha aparecido un objeto?», con aviso como mucho D=20 fotogramas después de aparecer. Escena de 128x128, fondo conocido, luz que deriva ±4 %, ruido 0,02.
Hipótesis H: el objeto contiene en cada instante un cuadrado de s=8 píxeles de lado con contraste >= 0,2 (mismo signo en todo el cuadrado), y sigue presente al menos 20 fotogramas.

- CERTIFICADO: mirar un punto cada 8 píxeles, un barrido cada 20 fotogramas, umbral 0,1 y relectura de los positivos. Sale de H, sin datos.
- RIVAL FUERTE: la configuración más barata (puntos cada 8-64 o sumas de bloque de 8-64, periodo 1-40, umbral libre) que pasa la prueba de fallos <=1 % en los datos de ajuste (Clopper-Pearson 95 % con Bonferroni) y <=1 % de barridos vacíos con falsa alarma. A las sumas se les cobra 1 conversión por bloque, lo más favorable para ellas.
- Referencias flojas, solo como contexto: leer todo siempre y leer todo cada 20 fotogramas.
- Ajuste y examen con dígitos distintos de scikit-learn (objetos de 64x64). Examen 2: objetos mínimos permitidos por H (cuadrado 8x8). Examen 3: mínimos con mitad más clara y mitad más oscura en bandas junto al cuadrado (los bloques pueden cancelarse). Examen 4: fuera de H (cuadrado de 5x5).
- ÉXITO A (ahorro): el certificado gasta menos conversiones en reposo que el rival, con fallos <=1 % en el examen 1.
- ÉXITO B (garantía): en los exámenes 2 y 3 el certificado falla <=1 % y el rival no.
- FRACASO: si no se cumple ninguno. Se espera perder A, porque el rival aprovecha que los dígitos son grandes. El examen 4 debe romper el certificado.
- Se cuentan conversiones (lecturas), no vatios.
