# Refutacion 3: resultados 09, 10, 11 y 12
Ningun teorema ha caido. Se recortan varias conclusiones practicas. Pruebas repasadas a mano; programas en `refuta_3_*.py`. No he repetido las simulaciones largas de 10 ni las 48 familias de PHI CORE (solo rehice su tabla desde los datos crudos).

## 09. Torre de secretos y aduana: CORREGIDO, variante de algo conocido, probar
- T1 a T6: pruebas correctas. Son consecuencias cortas de resultados conocidos (Pinsker, procesado de datos, Ville). T4 es el argumento de la maquina-tabla.
- **El titular "sin que cuele fallar adrede" es falso para la aduana.** Maquina que trae de serie una ventaja sobre la referencia, contesta siempre con lo de fabrica y usa lo vivido solo para fallar cuando el examen no cuadra con su familia. No inventa mejor que al nacer. Piso 2, 240 familias, 9 casillas vistas: cruce 60,7, ventaja 78,2, magnitud 60,7, y pasa la aduana en 3 de 3 series. La misma sin sabotear: 0 de 3. Con 4 casillas la magnitud es 3,1 +- 1,1 y no pasa (0 de 6). El autor avisaba del hueco en un matiz, pero no lo probo.
- Arreglo: exigir tambien propia - nace > 0. Tapa este caso, no el de la que ademas nace torpe. Solo C cierra del todo.
- **Rival que faltaba:** "propia - referencia congelada" a secas da lo mismo que su magnitud en sus maquinas de prueba (Taller 10,2 y 10,2 en mis 480 familias; su tabla no ensena ningun caso donde el cruce cambie el veredicto). Donde el cruce si hace falta es en la innata honrada: ventaja 38 y 78, cruce 0.
- La prueba con PHI CORE no podia certificar C: con 24 observaciones el liston ideal V es 100 % y con 12 es 96,6 %. "Altura ninguna" estaba decidido de antemano por C; solo informa el cruce. La tabla se repite igual desde los datos crudos.
- Fallo del nucleo CONFIRMADO leyendo `_parte` y `piensa`: con menos de 3 episodios `V = V or A`, y puede decir "fiable" sin datos apartados. Ojo: su examen usa `largo=n+1`, un solo episodio, asi que ahi pasa siempre.
- Antecedente: separar habilidad de lo que viene de serie y de la experiencia (arXiv 1911.01547).

## 10. Ley del cuarto: AGUANTA, variante de algo conocido, probar
- Teoremas 1 a 5: pruebas correctas, tambien el paso 4 del primero con planes adaptativos. Repetidos iguales: 0,1012, x=0,6120, 27,03 %, los cinco ruidos criticos y los 2.774.856 casos.
- Rival nuevo: Thompson conjunto con el mismo previo y la misma fraccion fresca, 24 repeticiones. La criba gana en los cinco casos: 0,552 contra 0,470; 0,195 contra 0,098; 0,034 contra 0,001; 0,327 contra 0,209; 0,244 contra 0,191. Es una sola version de Thompson, sin ajustar.
- La ganancia practica esta inflada: "2 a 17 veces" es frente a ir de uno en uno. Frente al lote optimo de su propia tabla son 1,35 a 2,3 veces casi siempre (8,6 y 9 solo donde el lote casi no gana nada).
- En el unico aprendiz de verdad pierde. La regla "acepta si nota > d s2/sigma2" es la media a posteriori de siempre, y necesita conocer d, s y sigma.
- Antecedentes: carteras de experimentos con efectos sorteados de un previo (arXiv 2412.05508, 1805.11754). No encontre la cota de un cuarto.

## 11. Fabricas de piezas: CORREGIDO, variante de algo conocido, probar
- Teoremas 1 a 4: pruebas correctas. El segundo caso de la prueba del 1 no puede darse con f>=2, pero no hace dano. Programa propio: teorema 4, 3.600 pruebas anidadas, 0 fallos; el contraejemplo cruzado se confirma (hueco de 1 bit).
- **"Conservacion" es una cuenta de usos, no de bits.** La suma de (usos-1) tiene tope, pero cada uso se paga por el tamano de la pieza: anadir pisos puede ahorrar mas bits. "El doble de pisos exige cuadruplicar n·p" solo vale si ya se esta en el techo.
- **"Con fabrica gana 1,42" no mide fabricas.** Ese mundo son 3 plantillas de 5 casillas con 3 huecos libres: piezas de un piso. El mundo que si tiene fabricas es el anidado, y ahi empata. Una ronda da lo mismo que la torre.
- El rival no tenia freno. Mezclado con "columnas" y "uniforme" segun aciertan: en el mundo sin piezas gana el rival por 1,47 +- 0,07 (antes perdia por 5,91). En plantillas las piezas siguen ganando (1,52 +- 0,08, 6 de 6); anidado, empate; cruzado, pierden 1,75.
- Rival de grupos (mezcla de Dirichlet): pierde contra las piezas en plantillas (1,94), anidado (0,81) y cruzado (4,66); empata sin piezas.
- Lo aprovechable es una sola ronda de lo comun a cada pareja, que ya se hace en bibliotecas de programas (arXiv 2212.04596). Sin medir en el nucleo.

## 12. Preguntas gemelas: AGUANTA, variante de algo conocido, no aporta
- T1 a T5: pruebas correctas. T3 comprobado con todos los repartos de n=12, 18 y 24: optimo en rho 0,05 a 0,4 y falla en 0,45, como decia su umbral de 0,418.
- La ventaja de los trios es minima (con rho 0,05 y n=24, 0,464 contra 0,460).
- Rival que faltaba: aprender juntas dentro de una fibra, con salto tras 8 iguales y biseccion. Con pieza "y" visible siempre es mejor que los gemelos con 20 y 40 preguntas (41 y 94 contra 22 y 91). Con pieza visible en el 20 % de las fibras ganan los gemelos (77 contra 66, 97 contra 80, 91 contra 55, con 80 preguntas). En 60 mandos y pieza "y" empata o gana el rival (56, 88, 100 contra 52, 80, 100; 25 mundos); con tabla al azar ganan los gemelos.
- Sus cifras de `salta`, parejas y trios se repiten exactas en los casos que relance.
- Nucleo, pieza `rara7`, 40 mundos: 0,988 a 0,990, mejor en 1, peor en 0. Nada. El autor tampoco recomienda activarlo.
- Antecedentes: aprendizaje exacto de juntas con preguntas (arXiv 1706.06934).
