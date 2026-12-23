# Familias ajenas del examen ciego (publicar solo después del examen)

Escritas el 23-12-2026 por un agente de IA que solo leyó `CONTRATO.md`, `PREREGISTRO.md`, `comun/mundo.py` y `comun/correr.py`. No vio ni el agente conjunto ni los rivales.

## Reparto
- 60 vidas (semillas 0 a 59) × 10 mundos: 5 del catálogo y 5 ajenos por vida, en orden sorteado. Raíz de semilla 88217 (el reparto de familias, 88218); la pública es 7001.
- 12 familias × 25 mundos. En cada vida sale una familia repetida (2 mundos) y otras tres sueltas.
- Cada mundo ajeno parte de `efectos_catalogo` y cambia 1, 2 o 3 de sus 6 acciones (sorteo uniforme). Todas las acciones ajenas de un mundo son de la misma familia.
- **Repetición dentro de la vida:** por cada familia de la vida hay una bolsa de 2 leyes ajenas. Cada acción ajena toma una de esa bolsa con probabilidad 0,6; si no, estrena parámetros. La variable cambiada se sortea en cada acción, como en el catálogo. Las piezas de catálogo que llevan dentro algunas familias salen de la bolsa de leyes de la vida con probabilidad 0,6.
- Una acción ajena que toca una sola variable toca además, con probabilidad 0,3, una segunda variable con una ley normal del catálogo.
- El ruido y el número de acciones ajenas se sortean antes de filtrar, para que el filtro no cambie su reparto.

## Las 12 familias
`t` es la variable que cambia, `s` el estado antes de la acción; todo es módulo 5 salvo que se diga otra cosa.

| Código | Nombre interno | Qué hace | Lo no visible |
|---|---|---|---|
| F1 | turnos | La acción alterna entre 2 leyes (a veces 3) del catálogo: la primera vez usa la primera, la segunda vez la segunda, y vuelta a empezar. Una de las ramas puede ser «no cambia». | Cuántas veces se ha usado cada acción ajena, módulo 2 o 3. Empieza en 0 en cada `reset`. |
| F2 | mediana | `t` ← mediana de 3 variables (70 %) o de las 5 (30 %), más una constante. | Nada |
| F3 | persigue | `t` se mueve en una recta con paredes, no en un círculo: da 1 paso hacia el valor de otra variable, o hasta 2 sin pasarse, o se aleja 1 (con empate, baja). | Nada |
| F4 | bolsillo | Hay un bolsillo oculto con un valor. La acción saca lo que hay (más una constante) a `t` y guarda el valor que tenía `t`. Todas las acciones ajenas del mundo comparten el bolsillo. | El valor del bolsillo (0 a 4). En cada `reset` vuelve a un valor fijo del mundo. |
| F5 | interruptor | Si se cumple una condición visible se aplica una ley del catálogo; si no, otra (o «no cambia»). La condición es «la variable p vale uno de 2 o 3 valores» o «la variable p es mayor que la q». | Nada |
| F6 | recuento | `t` ← cuántas de las 5 variables tienen un valor de cierto conjunto (0-1, 0-2, 3-4, 2-4, pares, impares), más una constante y, la mitad de las veces, más la propia `t`. | Nada |
| F7 | apodo | `t` ← tabla fija de una sola variable que no es de la forma a·x + c (coincide con esas rectas en 3 de 5 valores como mucho). Alrededor de la mitad son permutaciones. | Nada |
| F8 | anterior | Se aplica una ley del catálogo si la acción anterior (la que sea) está en un grupo de 2 o 3 acciones; si no, otra ley (o «no cambia»). Tras un `reset` cuenta como «no está». | Si la última acción estaba en el grupo de cada acción ajena |
| F9 | trasvase | Entre 3 variables, la mayor da 1 o 2 unidades a la menor, sin dar más que la diferencia entre ambas. Los empates se resuelven con un orden fijo. Si son iguales, no pasa nada. | Nada |
| F10 | humor | Ley del catálogo más un desplazamiento que depende del «humor» del episodio. | El humor (2 o 3 posibles). Se sortea en cada `reset` y dura todo el episodio. |
| F11 | acarreo | Dos variables forman un número de dos cifras en base 5; la acción suma o resta una cantidad fija, con acarreo, módulo 25. | Nada |
| F12 | puntero | `t` ← el valor de la variable **señalada** por otra: `s[(s[p] + k) mod 5]`, más una constante en parte de los casos. | Nada |

Ocho familias (F1, F2, F4, F6, F8, F9, F10 y F12) no se pueden escribir con ninguna tabla de dos variables visibles: en todas sus acciones, la mejor tabla falla en al menos el 10 %. F3, F7 y F11 sí caben en una tabla de dos variables. F5 cabe en algunos casos.

## Filtros del generador
Una acción ajena se vuelve a sortear si, en 120 paseos al azar de 20 pasos con el ruido del mundo:
- la mejor de las 355 leyes (entre ellas está «no cambia») falla en menos del 34 % en todas las variables que toca, o
- cambia el estado en menos del 38 % de los casos, o
- repite exactamente otra acción ajena del mismo mundo.

El mundo entero se descarta si `tarea` no encuentra 4 de 4 tareas. Los umbrales van por encima de los pedidos (25 % y 30 %) para dejar margen. **Consecuencia:** las leyes ajenas del examen son más visibles que unas sorteadas sin filtro.

## Comprobaciones
`comprueba.py` mide todo de nuevo con sus propias funciones y otras semillas; los resultados están en `comprobacion.json`, con el desglose por familia en `por_familia`. Para las tareas usa las mismas semillas que `correr.py`.

Dato extra, `fallo_de_la_mejor_ajustada`: con 300 unidades de exploración al azar y con ruido, se busca la ley que mejor ajusta entre la verdadera y 60 al azar de la misma familia y se mide su fallo. Da 0 en las 600 acciones, así que los datos bastan para distinguirla de esas 60. **No** prueba que sea fácil para quien no conoce la familia.

## Excepciones raras (`excepciones.py`, semillas 0 a 9, 100 mundos)
Mundos del catálogo en los que 1 o 2 acciones se saltan su ley en pocas transiciones. Hay 25 mundos de cada tipo. La raíz de semilla es 88317 (el reparto, 88318).

| Tipo | Cuándo salta | Qué pasa entonces |
|---|---|---|
| raras1 | Dos variables tienen a la vez un valor concreto cada una | Se suma una constante a lo que manda la ley |
| raras2 | Tres variables suman al menos 10 u 11 | La variable no cambia, o se suma una constante |
| raras3 | Tercera vez seguida (o más) de la misma acción | La variable no cambia, o se suma una constante |
| raras4 | Dos variables son iguales y una tercera tiene un valor concreto | La variable queda en un valor fijo |

## Límites
- El autor es otro agente de IA, posiblemente con ideas parecidas a las de quien construyó el sistema. «Ajena» no garantiza que nadie la hubiera previsto.
- F1, F5, F8 y F10 están hechas con piezas del catálogo; lo ajeno es qué decide cuál se aplica.
- Son mundos de 5 variables y 5 valores, sin leyes que cambien a mitad de la vida.
