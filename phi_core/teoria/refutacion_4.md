# Refutacion 4: resultados 13, 14, 15 y 16
Las demostraciones de los cuatro .md aguantan, repasadas paso a paso. Cae el punto 4 de 13 tal como esta resumido. Lo que mas se encoge son las ganancias: en los cuatro faltaba un rival sencillo. Programas: `refuta_4_*.py`. Nucleo usado: sha 8fdc3e1c.

## 13. El foco y SONDA: CORREGIDO, variante de algo conocido, probar
- Teoremas 1 a 4 y corolarios: correctos. Programa propio, 4.000 familias de hasta 7 casos con optimo exacto: 0 violaciones de la cota de cargas, de la de 1/M y de la de capas.
- **Punto 4 del resumen, falso como esta escrito.** Mezcla dos focos: kappa = M/media (punto 2) y kappa = M/p con p la densidad minima (el que usa la prueba en 13.md). Contraejemplo: N casos; A = la mitad; A mas un caso x; y {z} con peso minusculo. Con N = 1.000, kappa = M/media = 2,0 y el techo seria 8,4; la ganancia real es 167 (azar sin repetir) o 333 (con repeticion). Con kappa = M/p el techo es 4.201 y se cumple, pero no dice casi nada.
- **Rival que faltaba dentro del nucleo:** "cobertura" (caso mas lejano a lo visto) hasta que una sospecha pasa de 0,25, y luego partir candidatos igual que SONDA. 40 mundos, acierto en la excepcion:

| excepcion | obs. | azar+parche | cobertura | SONDA | SONDA - cobertura |
|---|---|---|---|---|---|
| dos valores cualesquiera | 100 | 0,226 | 0,875 | 0,825 | -0,050 +- 0,138 |
| dos en un extremo | 100 | 0,575 | 0,950 | 1,000 | +0,050 +- 0,068 |
| dos iguales y otra fija | 100 | 0,277 | 1,000 | 1,000 | 0 |
| dos valores cualesquiera | 60 | 0,051 | 0,450 | 0,425 | -0,025 +- 0,162 |
| dos iguales y otra fija | 60 | 0,026 | 0,829 | 1,000 | +0,171 +- 0,116 |

- Lectura: lo que gana es partir candidatos tras la primera sospecha. Preguntar por el foco solo se nota con pocas observaciones y excepciones baratas.
- Se repiten: 51,7 / 25,6 / 11,6 y 13,9 +- 6,2; focos 1,57 y 6,69; 27,7 / 7,0.
- No he repetido las pruebas con cambio de mundo ni las del lenguaje enteros (6 mundos, no prueban nada).
- Antecedentes: cobertura de tiempo minimo (arXiv cs/0304039 y trabajos de Feige, Lovasz y Tetali) y localizacion adaptativa de fallos por combinaciones de mandos (locating arrays, arXiv 2310.07448).

## 14. Censo de gemelos: CORREGIDO, variante de algo conocido, no aporta
- T1 a T5: pruebas correctas. Programa propio, 20.000 mundos ocultos al azar: T1, 0 violaciones. La version simple si pasa de n (3 casos), como decia.
- **Sin ruido, vivir dos veces cada pasado es tirar observaciones.** Con el mismo gasto, el estimador de cumpleanos de siempre (2m pasados distintos, una vida, parejas entre coincidencias) queda a menos de x2 en el 99 % con 200 estados y m=30; el censo, en el 87 %. El rival elegido, contar distintos, era flojo.
- **Con ruido 0,1 tambien hay rival mejor.** Con los mismos datos y sin decirle el ruido, juntar vidas a menos de 1,5 veces la distancia entre gemelas acierta (x2) en el 90 % frente al 20 % (200 estados, m=30) y 100 % frente a 72 % (m=60). En mundos con clases parecidas: 72 % frente a 43 %, y 82 % frente a 77 %. En 1 estado los dos aciertan a x2, aunque el rival dice 1,3.
- La estimacion del censo no es un suelo: con 1 estado y ruido dice mas de 1 en el 53-92 % de los mundos (por poco). El suelo aproximado repite su fallo del 28 % con m=30.
- Queda en pie el teorema como suelo, pero su certificado con ruido da 1-3 donde hay 7-66, y el propio autor no lo activaria: pide 1.020-2.040 observaciones y ensena peor.
- Antecedentes: (traza)^2/traza del cuadrado como rango efectivo (por ejemplo arXiv 2408.00314 para trazas de potencias a partir de copias) y cumpleanos. No encontre el uso exacto como suelo de estados con vidas repetidas.

## 15. Variable oculta real: CORREGIDO, variante de algo conocido, probar
- Teoremas A a D: pruebas correctas. Fuerza bruta propia en 9 tamanos: 13.757.696 parejas, 0 fallos de A y B. Incluye (4,3,2,3), que el autor dejo sin comprobar: 2.016 tablas, 8.257.536 parejas, 0 fallos.
- Las cifras de fuera del nucleo se repiten exactas (0,545 / 0,782 / 0,944 y 0,475 / 0,694 / 0,896). Un EM de clases latentes hecho por mi pierde contra todos: es flojo y no lo cuento.
- **Las ganancias dentro del nucleo estan infladas por el rival.** El autor tenia "vecinos" fuera pero no lo metio dentro. Hecho lenguaje, con el nucleo actual y 300 observaciones:

| universo | sin tipos | automatas | vecinos | tipos |
|---|---|---|---|---|
| tabla (semillas 11-18) | 0,587 | 0,495 (solo 2 semillas) | 0,886 | 0,949 |
| con estado (semillas 11-16) | 0,354 | 0,870 | 0,989 | 0,981 |

- Inventar la variable aporta +0,06 en la tabla (7 de 8 semillas) y nada con estado. El resto lo da mirar filas parecidas, sin inventar nada.
- **Lo del fallo de la vigilancia ya no vale:** con nucleo.py actual, 0 avisos falsos en las 14 ejecuciones con tipos; en la semilla 11 sale 0,967, no 0,260. En las otras 36 hubo 1 aviso (con estado, sin tipos). El error de automatas tampoco sale.
- Sin repetir: memoria entre universos y falsas alarmas en tablas al azar.
- Antecedentes: completar una matriz con el minimo de filas distintas, unicidad de completado (arXiv 1503.02596, para rango bajo), coloreado unico. No encontre el "si y solo si" exacto; es corto.

## 16. Reparar por el rastro: CORREGIDO, variante de algo conocido, no aporta (hoy)
- Teoremas 1 y 2, proposiciones 3 y 4: correctos. Programa propio: 3.000 leyes al azar, lema y profundidad del arbol, 0 fallos.
- Las cifras se repiten (0,0237 frente a 0,0459; 0,0057 frente a 0,0149; enchufe 0,125 a 0,015).
- **Rival evidente que faltaba:** mirar solo las casillas que algun dato usa y cobrar ln(3 por cuantas son). Con m=100 y 200 da exactamente lo mismo. Con m=50 gana al rastro: 0,0391 frente a 0,0573 (diferencia 0,018 +- 0,008). Arreglos falsos sin cambio: 0,01 por mundo frente a 0. La ventaja en datos es no cobrar por casillas que nadie toca, no el rastro del fallo. El rastro si ahorra trabajo: 0,4 frente a 12,8 mil pasos quitando las no usadas (no 140).
- Si las casillas cambiadas se sortean entre todas las usadas y no entre las frecuentes, la ventaja baja: 0,0046 +- 0,0045 (m=100) y 0 (m=200).
- Dentro de PHI CORE las maquinas tienen de 2 a 12 estados: decenas de casillas. Con S=96 su propia tabla no da ventaja en datos. No esta medido en el nucleo. Reconsiderar si hay leyes de miles de casillas.
- Antecedentes: diagnostico por conflictos, compresion de muestras. En la red solo sale reparacion de programas con trazas (arXiv 2304.12743), sin esta cota.

Limites: pocas busquedas en la red; que no haya encontrado algo no prueba que sea nuevo. Mis rivales son una sola version de cada uno, sin ajustar.
