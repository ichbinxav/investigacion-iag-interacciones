# La Inventora: qué le pusimos y qué crea ella

Escrito el 23-12-2026 a las 12:45, **antes** de leer el examen de práctica v4 (está corriendo; no he abierto ningún resultado).

## Qué pusimos nosotros (mecanismos fijos, iguales para todas las máquinas)
- **El motor:** búsqueda de la ley de cada variable y acción, puntuada por evidencia; ruido estimado; exploración por entropía. Lo comparten Nueva, Memoria, Compresor, Inventora y Referencia.
- **El lenguaje de partida:** 21 formas de ley (`cat`, `gb`, `gp`, `pg`, `ib`, `ip`, `ci`, `n2`, `n2g`, `n2u`, `n3`, `n3g`, `ni`, `ap`, `nap`, `app`, `gg`, `pt`, `nci`, `n3u` y `pieza`): copiar, sumar módulo 5, condiciones, depender del paso anterior o del reloj, y **tablas en blanco** de 2 o 3 huecos.
- **Las reglas de reutilización:** que una tabla guardada se pueda usar con otro orden de variables, signo, desplazamiento o una ley sencilla sumada («disfraces»), y cuántas piezas probar por mundo (40).

## Qué crea la máquina sola
- **El contenido de cada pieza.** Las operaciones ocultas de cada vida (6 por vida, al menos 4 imposibles de escribir con el lenguaje de partida, comprobado con programa) no están en el código. La máquina rellena una tabla en blanco con lo que observa, comprueba que explica los datos y la guarda.
- **Su biblioteca:** qué piezas conserva, cuáles completa con mundos posteriores y cuáles usa más.
- **Sus recuentos:** qué formas de ley y qué ruido son frecuentes en su vida.

Lo que **no** crea: formas de ley nuevas. Una pieza es siempre una tabla; no inventa, por ejemplo, un bucle ni una variable oculta.

## Rivales (mismo motor, mismas observaciones, mismo límite de 30 s por mundo)
| Máquina | Qué tiene |
|---|---|
| Nueva | Nada entre mundos |
| Memoria | Recuerda leyes enteras y los mismos recuentos; no parte ni combina |
| Compresor | Saca piezas de lo ya resuelto, al estilo Stitch, cuando se repiten |
| Inventora de otra vida | Piezas de una vida sin operaciones en común: mide si ayuda «tener piezas» o «tener estas piezas» |
| Referencia | Se le da la biblioteca verdadera: es el techo |

## Qué demostraría y qué no
- **Sí:** que una pieza creada por la máquina, que no estaba en su lenguaje, abarata aprender mundos posteriores más que recordar leyes, con el mismo presupuesto.
- **No:** los mundos de práctica y sus cuatro tipos de examen los escribí yo, que también construí la máquina. Es desarrollo, no prueba. La prueba es la de `../REGLAS.md`, congelada, con mundos escritos por otro agente.
- Coste: la Inventora gasta más cálculo por mundo (4–5 s frente a 3 s). Se publica.

## Incidencias de la tanda v4
- Disco lleno a las 11:16: mató la vida 5 de la Memoria sin mensaje. Reanudada desde su punto de control.
- 2 mundos de la Inventora (vida 5) pasaron el tope de 30 s y cuentan como fallo.
