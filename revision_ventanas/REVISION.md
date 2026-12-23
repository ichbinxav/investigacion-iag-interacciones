# Revisión de la demostración de ventanas

23 de diciembre de 2026. Revisa [DEMOSTRACION.md](../ventanas/DEMOSTRACION.md), que escribió otra conversación. No he cambiado nada allí.

## Veredicto

**La demostración es correcta, hasta donde he podido comprobar.** La he seguido entera, línea a línea, y no he encontrado ningún hueco. Mis programas tampoco encuentran ningún contraejemplo.

## Qué dice, en llano

Hay una fila de bits y una ventana de ancho w que se desliza. En cada posición hay que saber si dentro hay al menos k unos, leyendo lo menos posible.

- **Primera parte:** la regla «lee por la derecha hasta decidir» desperdicia, en el peor caso, justo lo que dice la fórmula.
- **Segunda parte:** ningún otro método exacto y sin azar tiene un peor desperdicio menor.

«Desperdicio» son las lecturas de más respecto a las mínimas que bastarían si ya se conociera la respuesta.

## Qué he comprobado

| Prueba | Tamaño | Fallos |
|---|---|---|
| Lectura paso a paso: lemas 1 a 4, cotas, cadena extrema y los tres casos del adversario | Todo el texto | 0 |
| Mejor método posible, por fuerza bruta | 364 casos, hasta 14 bits; 106 pasan por el caso difícil (Paso 7) | 0 |
| La regla de la derecha, en todas las cadenas | Los mismos 364 casos | 0 |
| Buscar una cadena larga que supere la fórmula | 19,8 millones de cadenas, anchos de 3 a 18 | 0 |
| La cadena extrema del Paso 4 alcanza la fórmula | 31.132 cadenas | 0 |
| El adversario de la segunda parte | 395.216 partidas contra cuatro tipos de lector | 0 |

Los [programas](juego.cpp) están escritos aparte y no usan las ideas de la demostración: el mínimo de lecturas se calcula por fuerza bruta en las cadenas cortas y con otro método, por caminos, en las [largas](largas.cpp). El adversario sí es el de la demostración, escrito de nuevo a partir del texto.

## Con qué cuidado hay que contarlo

1. **No vale para k = 1 ni para k = w** («al menos uno» y «todos»). El enunciado ya los excluye, y hace bien: ahí la fórmula falla en 26 de 90 casos. Es fácil olvidarlo al resumir.
2. **Es un límite, no un ahorro.** Dice cuánto se desperdicia como mucho y que no se puede bajar. No promete leer menos en datos reales.
3. **Habla del peor caso.** Un método con azar, o uno pensado para la media, podría hacerlo mejor.
4. **Los bits se leen sin error y todos cuestan igual.**

## ¿Es nuevo?

No lo sé. Los cinco artículos que cita con número de arXiv existen y, por su resumen, van de temas cercanos. No he leído los artículos enteros ni he repetido la búsqueda de antecedentes.

## Qué falta

- Que la lea un matemático de fuera, sobre todo el Lema 2 y el Paso 7.
- Preguntarle también si lo conoce ya con otro nombre.
