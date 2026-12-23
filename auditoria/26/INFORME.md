# Auditoría 26: votos_cifar10h

23-12-2026. Los originales no se han tocado.

## Veredicto

**Los números son correctos y la conclusión principal aguanta: parar por ventaja de votos gana al número fijo, y por más de lo que decía.** Lo que falla es la conclusión sobre la regla de certeza: se abandonó probando un reparto de rondas que no era el de LII. No he encontrado una regla de parada claramente mejor.

## Comprobado

- `dificiles.py` y los cuatro modos de `posterior.py`, ejecutados otra vez: salida idéntica a sus registros. Las huellas de los cuatro programas y del protocolo cuadran.
- Recalculado con código propio (`comprueba.py`), orden por identificador: 34.012, 110.000 y 47.881 votos; 99,62, 99,56 y 99,72 % de ganadores; 88, 93 y 87 errores. Todo igual.
- Con órdenes al azar, la ventaja gasta menos y conserva igual o más que el número fijo en 20 de 20.
- No hay parejas persona-imagen repetidas.

## Fallos

**Medios**
1. **La regla de certeza se juzgó con unas rondas que no eran las de LII.** `PROTOCOLO.md` dice «Rondas de igual tamaño: 5 (como LII)». Con primera ronda del 75 % y bloques de 128 evita 131 encargos por identificador (5,1 %), no 18 (0,7 %), y supera el 3 % que se había puesto como límite (`lii.py`). La auditoría 16 ya reprodujo el 157.
2. **El segundo motivo de abandono no podía salvar a casi nadie.** Compara una regla que conserva todo con otra que puede perder el 0,5 %. Como comprar el 30 % ya conserva el 99,5 %, una regla exacta tendría que ahorrar más del 35 %.
3. **Las cuatro tandas se comparan en precio con 11 votos fijos, que son peores.** El rival de igual calidad son unos 18. El error iba en contra de la propia regla.
4. **El −93,4 % no se puede comprar tal cual.** Exige ir voto a voto, hasta 51 vueltas en alguna imagen, y se mide contra 51 votos pedidos para otro fin.

**Leves**
5. La nota «conserva» usa un panel que contiene los votos de la propia regla. Con votos que la regla no ve, el fallo de las cuatro tandas sube de 0,39 a 0,63 %, pero la ventaja es la misma.
6. El orden por identificador es algo favorable: las primeras personas aciertan más (95,35 % en el primer quinto y 94,33 % en el último; p = 0,011). Conviene citar los órdenes al azar.
7. El «72 % con 20 órdenes al azar» mezcla reglas de 3, 4 y 5 votos de ventaja y de 8 a 23 votos fijos.
8. «Casi todos los errores» en las imágenes dudosas son 73 de 88. Y esas imágenes se señalan con el panel completo, que en vivo no existe.
9. Los empates se resuelven por número de clase: 20 imágenes con 11 votos fijos y 13 con cuatro tandas. No cambia nada importante.

## Mejoras y su medida

Elegí todo en 3.000 imágenes y lo medí una vez en las otras 7.000, con 40 órdenes nuevos (`examen.py`). El trabajo original sí había visto esas 7.000 al escoger sus reglas. El primer intento se cortó por un error de programa antes de dar ningún resultado.

| Qué | Antes | Después |
|---|---|---|
| Rival de las cuatro tandas | 11 votos fijos, peor calidad | 18,2 votos fijos, misma calidad |
| Ahorro de las cuatro tandas a igual calidad | 56 % frente a 11 votos | **73,4 %** (72,2 a 74,6) |
| … juzgado con votos que la regla no ve | sin medir | 72,4 % (69,8 a 74,4) |
| … juzgado con la etiqueta oficial | sin medir | 74,5 % (71,6 a 75,3) |
| Ahorro de parar con 3 de ventaja | 69 %, por identificador | 73,4 % (71,7 a 75,1), al azar y con tope de 20 votos |
| Regla de certeza con encargos enteros | 18 evitados | 131 por identificador; 143 de media al azar |

Los intervalos remuestrean imágenes; no miden otro conjunto de datos.

**Probado y sin mejora**
- **Parar por probabilidad, aprendiendo qué clases se confunden:** con tandas, 4,66 votos en vez de 4,84, pero discrepa algo más del panel (0,43 frente a 0,39 %). Con dos o tres niveles de dificultad es peor (solo desarrollo).
- **Otras tandas:** de 9.184 combinaciones, la mejor quita un 2 % de votos, pero necesita 177 encargos en vez de 175. No se adopta.
- **Quitar a quien falla mucho:** aun sabiendo quién es, ahorra entre un 1 y un 3 % de votos (solo desarrollo).

Textos corregidos en `TEXTO_59_PROPUESTO.md`.

## Para la IAG (PHI CORE)

- **Puede servir:** dejar de preguntar cuando la ventaja basta y gastar lo que sobra en lo dudoso. Hoy `explora` gasta siempre las observaciones que se le dan. No lo he probado en PHI CORE, y con un presupuesto fijo, como el del examen, solo ayudaría si lo ahorrado se usa en otra parte.
- **Sirve como norma:** comparar siempre a igual calidad, y juzgar con datos que la regla no haya visto.
- **No sirve:** las cifras de ahorro. Es una regla conocida de etiquetado, no razonamiento general.

## Lo que falta

- Un conjunto más difícil y una compra real. Todo son votos ya recogidos de un caso fácil: el 95 % coincide.
- No ejecuté `votos.py` entero, porque pasa de 40 segundos. Las tablas A, A2 y B y la regla C no las he recalculado; la auditoría de reproducibilidad sí tiene ese programa en su lista.
- No tengo el CSV público: parto de `votos.npz`. Otro agente informa de que coincide.
- No abrí el original de LII; su regla la tomo del programa de la auditoría 16. Mi versión no trata igual los empates y por eso da 143 y no 157.
- La hora de `congelado.txt` es local: no prueba por sí sola que el protocolo fuera anterior.

Programas y registros en esta carpeta: `comprueba.py`, `lii.py`, `parada.py` (desarrollo), `personas.py`, `busca.py`, `examen.py`. Se ejecutan con `python -I -B programa.py votos.npz modo`.
