# Prueba de automejora: reglas

> Escritas el 23‑12‑2026, antes de construir la máquina y sin mirar los resultados del examen del agente conjunto. Cuatro revisores, en dos rondas, buscaron trampas; lo que encontraron está corregido aquí.

## Pregunta

¿Puede una máquina convertir lo que inventa en una capacidad que le abarata lo siguiente, incluso en un universo de otro tipo?

## Las máquinas

Todas parten del mismo lenguaje, el mismo motor y el mismo planificador. Solo cambia lo que conservan de un mundo a otro.

| Máquina | Qué conserva |
|---|---|
| **Nueva** | Nada |
| **Memoria** | Cada ley aprendida, entera, y la prueba con otras variables y otro desplazamiento. Lleva los mismos recuentos que la Inventora: clase y forma de ley, número de variables, papel, ruido y cuánto se repite. No parte las leyes ni las combina |
| **Inventora** (la nuestra) | Lo mismo, y además saca operaciones de dentro de las leyes, las usa como piezas nuevas y cambia cómo busca |
| **Compresor** | Rival con biblioteca, al estilo de Stitch: guarda una pieza si se repite y acorta la descripción. Es una versión nuestra, porque Stitch no trabaja con tablas incompletas ni estado oculto |
| **Referencia** | No compite. Es la Inventora con la biblioteca verdadera ya puesta y sin crear piezas: indica cuánto se podría ahorrar |

Guardar una ley aprendida entera y usarla después como pieza de otra cuenta como inventar una pieza.

Se publica también el mejor rival del examen anterior, pero no cuenta como mérito: la Nueva ya le gana sin memoria.

## La vida

- Una vida son **100 mundos** y tiene una **biblioteca oculta de 6 operaciones**. Al menos 4 no están en el lenguaje de partida; lo comprueba un programa.
- **Cinco universos:** 60 mundos usan la biblioteca, repartidos en cinco papeles distintos de 12 mundos. En la mitad, la operación va metida dentro de una ley mayor.
- Otros 25 mundos son del catálogo y 15 tienen leyes de usar y tirar.
- Los usos de la biblioteca nunca se repiten exactos. Las leyes del catálogo se sortean todas igual de probables.
- Cada mundo se corta en cuanto la máquina llega al 95 % de acierto, o a las 480 observaciones. Se cobra todo lo observado, y un mundo no aprendido paga 480 aunque la máquina pare antes.

## Cómo se mide

- **Coste de aprender un mundo:** observaciones hasta acertar el 95 %, mirando a las 15, 30, 60, 120, 240 y 480. No llegar cuenta como 960.
- **Cada mirada usa una copia que se tira**, con 600 predicciones iguales para todas. La copia no puede aprender durante el examen.
- **Fotos:** se copia cada máquina con 0 y con 100 mundos vividos. Todas las fotos resuelven los mismos mundos. En los pasos 1 y 2 se usa una copia nueva para cada mundo.
- **Coste total:** observaciones, cálculo, inventar entre mundos, comprobar y mantener la memoria. Una observación vale 0,02 segundos de cálculo, el cambio que ya usa el agente conjunto. Se publica también con 0,2 y 0,002.

## Qué cuenta como éxito

**«Gana»** quiere decir dos cosas: el ahorro medido es de al menos el 10 % y todo el intervalo del 95 % está por encima de cero. En el paso 3 solo cuenta el intervalo.

| Paso | Prueba | Tiene que ganar a | Lo que se podrá decir |
|---|---|---|---|
| **1. Acumula** | 12 mundos donde cada operación de su biblioteca va dentro de una ley mayor, junto a una pieza con la que no salió en la vida | Nueva, Memoria y ella misma recién nacida | «Usa piezas que ha inventado» |
| **2. Transfiere** | **Sexto universo:** 12 mundos donde esas operaciones salen solo en un papel nuevo | Nueva, Memoria y una Inventora que vivió **otra** biblioteca, sin ninguna operación en común | «Lo inventado le sirve en otro tipo de mundo» |
| **3. Aprende a aprender** | **Segunda vida:** 20 mundos seguidos, todos con una biblioteca nueva, cuatro de cada papel | Ella misma recién nacida, y mejorar más que la Memoria | «Inventa mejor que al nacer» |

Se comprueban en ese orden y se para en el primero que falle.

**Dos preguntas aparte**, que se contestan siempre y no frenan a las demás:
- **¿Sale a cuenta?** El coste total de los 100 mundos es menor que el de la Nueva y el de la Memoria, con todo el intervalo por encima de cero.
- **¿Supera a nuestra versión de un método conocido?** Gana al Compresor en el paso 1.

**Condición para todo: no se rompe.**
- Al repetir 10 mundos antiguos con 120 observaciones, no pierde más de 2 puntos de acierto frente a ella misma recién nacida.
- Da como mucho 6 falsas alarmas en los 600 mundos del catálogo, o no más que la Nueva en esos mismos mundos. Y avisa en al menos la mitad de los mundos con leyes de fuera.
- No deja sin aprender más de 5 puntos más de mundos que la máquina con la que se compara.

## Controles contra el autoengaño

- **El sexto universo es secreto.** Lo elige quien escribe los mundos, no sale en la vida y no se revela hasta congelar la máquina. No puede ser «decidir cuándo actúa una ley» ni «mover algo oculto», porque el primer borrador los nombraba. Hay 4 tipos, 6 vidas de cada uno, y el ahorro frente a cada una de las tres máquinas tiene que ser positivo en los 4.
- **La segunda biblioteca es nueva de verdad.** Un programa comprueba que ninguna de sus operaciones coincide con nada de la primera vida.
- **12 vidas sin biblioteca:** iguales a las otras, con los mismos papeles y formas, pero con una operación nueva en cada uso, también en el examen. Si el ahorro frente a la Nueva no es mayor con biblioteca que sin ella, no se pasa el paso 1.
- **Tiene que haber sitio.** La Referencia ha de ahorrar al menos un 40 % frente a la Nueva en el paso 1 y en cada uno de los 4 tipos del sexto universo, en 8 vidas de ensayo con otras semillas. Lo comprueba quien escribe los mundos, con la máquina ya congelada y sin ver su código. Si no llega, cambia los mundos antes de congelarlos.

## Tamaño

- **24 vidas con biblioteca y 12 sin ella.** Está hecha para ver ahorros del 25 % o más: con esa ventaja, y una variación media entre vidas, sale bien cerca del 90 % de las veces en el paso 1, contando el control sin biblioteca, y el 96 % o más en los otros dos.
- Con un ahorro del 15 % puede no verse: entre el 41 % y el 72 % de las veces. **No pasar no demostraría que no exista.**
- Tiempo previsto: unas 50 horas de cálculo, es decir, una noche larga en tu Mac con 8 procesos.

## Normas

- Primero se congela la máquina y después los mundos, con sus semillas y su huella. Se pasa **una vez** y se publica todo.
- Quien construye la máquina no ve los mundos, y quien escribe los mundos no ve la máquina.
- Un error de la Inventora que ha vivido, o pasar de 30 segundos, cuenta como 960. En cualquier otra máquina, incluidas la recién nacida y la de otra biblioteca, cuenta como empate. Un fallo del ordenador se repite con la misma semilla.
- Después de abrirla no se cambia nada. Lo que se analice luego se marca como «posterior».

## Lo que no demostrará

Pasar los tres pasos **no sería tener una IAG**. Son mundos pequeños y artificiales: también el sexto tiene 5 variables, 5 valores y 6 acciones. El juez es otra IA, no una persona de fuera. «Aprende a aprender» tampoco quiere decir que mejore sin fin.

---

## Anexo para quien la construya

**Cuentas.** La unidad es la vida. En cada vida, d = media de ln(coste de la otra) − ln(coste de la Inventora) en sus mundos. Ahorro = 1 − exp(−media de d). Intervalo: media de d ± t(0,975; vidas − 1) · desviación / √vidas. Entre dos cortes se interpola en log2, como en `lee_piloto.py`.
- **Paso 3:** cuatro máquinas viven seguidos los mismos 20 mundos: Inventora y Memoria, vividas y recién nacidas. Se usa el coste total, y lo gastado entre mundos se reparte por igual entre los 20. Hacen falta dos intervalos por encima de cero, sin mínimo del 10 %: la mejora de la Inventora, y esa mejora menos la de la Memoria. Tienen que cumplirse también contando solo observaciones.
- **Coste total de un mundo** (pasos 1 a 3): sus observaciones, 960 si no llega, más su cálculo; en media de logaritmos.
- **Coste total de la vida** (¿sale a cuenta?): suma por vida de lo gastado, con 480 observaciones por mundo no aprendido. Es un cociente de sumas en cada vida y luego la media de sus logaritmos. Los mundos no aprendidos se publican al lado.
- **Pasos 1 y 2:** el coste son observaciones. El coste total medio de esos mundos tampoco puede ser mayor que el de la máquina con la que se compara. Lo gastado en los 100 mundos anteriores no se carga al sexto universo, pero se publica.
- **Vidas sin biblioteca:** t de Welch por vidas, con el intervalo de la diferencia por encima de cero. Solo corren Nueva, Memoria e Inventora.
- **Repetición de mundos antiguos:** el intervalo de la diferencia de acierto tiene que quedar entero por encima de −2 puntos.
- **Error admitido:** como mucho un 2,5 % por cada etiqueta falsa y un 7,5 % entre las tres ramas (los pasos, el coste y el Compresor).

**La Inventora de otra vida:** en la vida v se usa la foto de 100 mundos de otra vida cuya biblioteca no comparte ninguna operación. No cuesta vidas nuevas.

**Cambios en el contrato** (`agente_conjunto/CONTRATO.md` no se toca; se hace una copia):
1. `explora()` se puede llamar varias veces, y `cierra()` ajusta con lo visto.
2. En el examen, todas las máquinas van con `usa=False`; solo pueden seguir lo oculto del paseo en curso. No se pasan tareas.
3. Se miden aparte el cálculo de explorar y cerrar, el de entre mundos y el del examen, que no se cobra. Se cobra un solo cierre: el del corte en que acaba el mundo.
4. Antes de contar se resuelve un mundo de calentamiento. Las máquinas de una vida corren alternadas en el mismo proceso.
5. Tope: 30 s de cálculo por mundo.
6. La biblioteca verdadera solo la recibe la Referencia: como tabla o, si tiene estado oculto, como tablas de cambio y de salida.
7. Las fotos se examinan en memoria y se tiran. Hacen falta unos GB libres de disco.

**Se publica sin decidir nada:** fotos con 25 y 50 mundos en el paso 1; la Inventora sin crear piezas y sin cambiar cómo busca, en 8 vidas; la parte del ahorro de la Referencia que consigue cada máquina; las operaciones de dentro y de fuera del lenguaje, por separado.

**De dónde salen los números:** `salida_techo.txt` (lo que ahorra un aprendiz ideal), `salida_piloto.txt` (ensayo con el agente real) y `salida_tamano.txt` (número de vidas).
