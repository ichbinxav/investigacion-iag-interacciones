# PHI e IAG‑Q: qué hay de verdad

> Revisión del 23‑12‑2026. Seis revisores, dos refutadores, dos revisores del propio informe y comprobaciones mías aparte.
> Material: `phi.docx`, `PHI_RESEARCH.zip`, los dos trozos de chat, la «historia científica» y el plan PHI CORE que pegaste.

## Conclusión

- **No hay una IAG ni un método nuevo demostrado.** Son técnicas conocidas, casi siempre bien aplicadas, en problemas pequeños e inventados.
- **IAG‑Q es sólido como código.** Los 23 programas funcionan (Q14 necesita tener a Q13 al lado). De Q01 a Q26 dan lo que dice el chat, salvo Q08.
- **PHI no se puede dar por comprobado.** No aparece ninguno de sus programas. De 44 bloques: 6 dan la misma cifra principal, 1 es una fórmula correcta, 19 son compatibles, 13 no se pueden comprobar y 5 son solo propuestas.
- **Hay cinco piezas útiles** para el agente conjunto. Están abajo, con sus condiciones.

## Las cinco piezas útiles

1. **Memoria de leyes con comprobación aparte (Q22).** Con el 90 % de tareas repetidas gasta un 60 % menos de preguntas; con el 50 %, un 27 % menos. Deja de compensar por debajo del 20–25 %. Solo probada sin ruido.
2. **Comprobar con preguntas nuevas antes de fiarse.** En leyes exactas, sin comprobar se acepta una falsa 87–91 veces de 100; con 5 preguntas nuevas baja a menos de 1 de cada 500. **Con ruido no basta:** hace falta comparar con el ruido medido y salir del rango ya visto.
3. **Reparar en vez de reaprender.** Una ley de 64 coeficientes se repara con 12 preguntas si cambió como mucho uno. Solo sin ruido y con leyes lineales.
4. **Certificar con dos cálculos baratos:** una solución rápida y un límite inferior. Si coinciden, es óptima. En cuanto el problema crece, casi siempre toca decir «no lo sé»: certifica el 22 % en 4 bits y nada en 8 bits al azar.
5. **Elegir los experimentos donde más discrepan las leyes, y en un rango amplio.** Las dos cosas ayudan; elegir importa más cuanto más ruido hay.

## PHI‑150 a 153, reconstruido

Con la ecuación de tu chat, en 200 universos. [Programa](reconstruido/phi150_153.py). Son míos los rangos, el ruido, los operadores, el tamaño del cambio y la regla de aviso, porque el chat no los da.

| | Chat | Reconstrucción |
|---|---|---|
| Estructura exacta | 19 de 30 (63 %) | 148 de 200 (74 %); compatible |
| Retraso al avisar de un cambio | mediana 1, máximo 2 | mediana 1, máximo 2; con más ruido tarda más |
| Falsas alarmas | no medidas | 8 en 200.000 pasos |

**Elegir los experimentos o hacerlos al azar**, en el mismo rango amplio y con el mismo coste:

| Ley acertada | Casi sin ruido: elegir / azar | Con 100 veces más ruido: elegir / azar |
|---|---|---|
| Tras 1 experimento | 92,5 % / 88,0 % | 65,5 % / 38,5 % |
| Tras 2 | 91,5 % / 89,0 % | **92,0 % / 59,0 %** |
| Tras 3 | 90,5 % / 89,0 % | 92,0 % / 68,5 % |
| Tras 5 | 91,5 % / 92,0 % | 90,5 % / 86,0 % |
| 5 más en el rango pequeño | 76,0 % | 25,0 % |

- Con muy poco ruido casi da igual. **Con más ruido, elegir gana claramente al principio**; el azar acaba alcanzándolo con más experimentos.
- La «variable invisible» es fácil: equivale a recordar el valor anterior.

## PHI‑140 y PHI‑146, reconstruidos

La historia que pegaste trae sus recetas. [Programa](reconstruido/phi140_146.py).

- **PHI‑146:** salen las 1.440 conexiones (320 en anillo, 640 en cuadrícula y 480 irregulares) y ninguna falsa, con 60 observaciones por red y quitando coeficientes diminutos.
- **PHI‑140:** el residuo señala el término que falta las 1.000 veces de 1.000. Estimar 0,349247 en vez de 0,35 es lo normal con un ruido de 0,005 a 0,01.

Son compatibles con lo que contó ChatGPT. Es lo esperable cuando la respuesta está en la lista de operadores que se le da.

## Tu tabla, fila por fila

| Capacidad | Chat | Mi valoración | Por qué |
|---|---|---|---|
| Aprender sin redes neuronales | 🟢 | 🟢 | Cierto en problemas pequeños, con métodos conocidos |
| Reducir observaciones | 🟢 | 🟢 | Hasta un 60 % con memoria si casi todo se repite |
| Construir certificados | 🟢 | 🟢 | Las cuentas son correctas, si la ley está entre las previstas |
| Diseñar experimentos | 🟢 | 🟢 | Con ruido, cerca de la mitad de experimentos que al azar. Empata con una secuencia fija bien diseñada antes |
| Descubrir leyes desconocidas | 🟢 | 🟡 | Escoge dentro de una lista que se le da hecha |
| Reconstruir variables invisibles | 🟢 | 🟡 | Solo el caso más fácil |
| Inventar operaciones compuestas | 🟡 | 🟡 | Encarecen la búsqueda fuera de su familia de tareas |
| Descubrir geometrías | 🟡 | 🟡 | Descubre conexiones, no geometrías |
| Detectar cambios | 🟡 | 🟡 | Funciona con poco ruido |
| Modificar su propio lenguaje | 🟡 | 🟡 | Q15 sube el grado y Q26 añade una operación. Siempre dentro de lo previsto |
| Algoritmos generales, automejora, cualquier física, superar a los mejores, IAG | 🔴 | 🔴 | De acuerdo |

## Donde el rival gana

- **Q30:** la regla aprendida resuelve 56 de 100 con su semilla, y unas 24 de media con otras. La eliminación de Gauss resuelve las 100.
- **PHI‑95/98:** el ahorro de 812 a 579 puertas usa un rival flojo. Un Gauss que prueba los seis órdenes de columnas también da 579: ahorro cero.
- **PHI‑124/126:** no son 435 frente a 3.020 preguntas, sino 435 frente a 500: un 13 %.
- **Q13:** frente a un buen orden fijo, elegir preguntas ahorra alrededor del 10 %, no el 22 %.
- **Q08:** la ventaja existe porque el rival gasta disparos en 108 medidas que no dicen nada. Si se quitan, el rival gana.
- **PHI‑133/135:** 14 frente a 12 de 36 es un empate.
- **Q04:** no encuentra las variables ocultas. El chat lo reconoce; el documento maestro no lo dice.

## El plan PHI CORE

**Estoy de acuerdo con la idea central:** parar de hacer experimentos sueltos, construir una sola máquina, empezar en pequeño y reservar familias que no haya visto.

**Ya se está haciendo.** El agente conjunto es ese motor en pequeño, con el criterio escrito antes de empezar:

| Lo que pide PHI CORE | Agente conjunto |
|---|---|
| Familias reservadas para el examen (30 %) | 12 familias ajenas, que quien lo construye no ha visto |
| Tres máquinas: sin memoria, con memoria, con invención | Sí: se prueba quitándole cada pieza |
| Aprender cada vez más deprisa | Solo en parte: vidas de 10 mundos, cortas para verlo |
| Contar todos los costes | Sí: cuenta operaciones y tiempo |
| Cambiar su propia forma de aprender | **No está** |

**Lo que cambiaría del plan:**

- **Falta un cuarto rival, de fuera.** Ganar a dos versiones recortadas de uno mismo no demuestra nada. Tiene que ganar al mejor método conocido.
- **Los objetivos del 80 % y el 50 % no salen de ninguna medida.** Lo mejor medido es un 60 % de preguntas, con casi todo repetido.
- **Los porcentajes 70, 45 y 10 % son impresiones.** Yo no los usaría para decidir ni para enseñarlos fuera.
- **La «abstracción automática» ya la investigan** DreamCoder y Stitch. En nuestras pruebas ahorra un 46–67 % dentro de la misma familia y empeora fuera.
- **Leonardo todavía no hace falta.** Estas reconstrucciones tardan segundos o pocos minutos en tu Mac.

**La prueba que yo haría después del examen:** vidas largas, de unos 100 mundos, con las tres máquinas y el mejor rival, contando lo que cuesta inventar. Si la curva de coste baja más que la del rival, hay algo. Si no, se sabe pronto y barato.

## La «historia científica» que pegaste

- **Sus cuentas están bien:** 26 cifras derivadas y 5 tamaños de grupo, recalculados con los números del documento.
- **Los temas de Q07 a Q25 están mal repartidos.** Por ejemplo, dice que Q16 a Q20 son sistemas cuánticos, y son funciones equivalentes y reutilizar leyes. Vale lo que hacen los programas.
- **Aclara algo importante:** muchas de las 153 iteraciones eran ideas, no programas. De las 132 que describe una a una, solo 44 traen alguna cifra.
- Dice de qué iba Q28: buscar una «métrica cuadrática oculta».

## Los veinte problemas (texto del 23‑12)

**Sirve como mapa, y su apartado IX es la mejor idea:** cinco universos y luego un sexto de otro tipo. Es la prueba que recogen las [reglas de automejora](../automejora/REGLAS.md).

**Cifras de su tabla que cambian al ponerles un rival justo:**

| Lo que dice | Frente a un buen rival |
|---|---|
| Interacciones: 92,69 % menos consultas | **3,74 %** frente al mejor plan fijo. El 92,69 % es contra leer una a una, y con lecturas simuladas |
| 435 frente a 3.020 consultas | 435 frente a 500: **13 %** |
| Circuitos XOR: de 812 a 579 | Un buen Gauss también da 579: **0 %** |
| PHI‑21: 98,13 % menos evaluaciones | Correcto y repetido: unas 80 veces más rápido que buscar en una sola dirección. Pero guardar una mitad y compartirla baja de 26.058 a 6.847 evaluaciones, y es entre 3 y 4 veces más rápido que PHI‑21 |

**Objetivos que cambiaría:**

- **«80–90 % menos de observaciones» depende del mundo, no de la máquina.** Con fórmulas cortas, ni un aprendiz perfecto que ya tenga la operación inventada pasa del 40–69 %. Con tablas arbitrarias, cualquiera que las recuerde ahorra más del 92 %. Hay que medir qué parte de lo posible se consigue. [Programa](../automejora/techo.py).
- **«Cero regresiones» no se puede demostrar con ruido.** Se puede poner un límite, y medirlo.
- **«Cualquier fenómeno computable identificable»** es demasiado: se sabe desde Gold (1967) que ninguna máquina puede identificar todas las funciones computables solo con ejemplos. Hay que decir qué familia.
- **La ecuación Q\*** está bien planteada, pero encontrar el plan óptimo es intratable en general. Lo realista es quedar cerca y acotar a cuánto.

## ¿Es nuevo?

No he encontrado publicada la combinación completa, pero **sí todas las piezas**. Que no la haya encontrado no prueba que sea nueva.

- [ALDER](https://arxiv.org/abs/2609.33728) (septiembre de 2026) es lo más parecido: elige experimentos por desacuerdo y coste, comprueba y sabe abstenerse. Usa un modelo de lenguaje para proponer.
- IBM tiene una [patente](https://patents.google.com/patent/US11657194B2/en) sobre elegir experimentos para modelos simbólicos. Hay que mirarla con un abogado antes de patentar nada en esa línea.

## Lo que corrijo de lo que te dije antes

- **«Elegir experimentos empata con el azar» era falso en general.** Solo pasa con casi nada de ruido. Con más ruido, elegir gana.
- Los archivos de resultados comparables eran 13, no 14.
- Elegir preguntas en Q13 ahorra alrededor del 10 %, no el 22 %.
- «Se equivoca las 100 veces» en Q13 no es una medida: el programa siempre termina con una respuesta.
- «Con 4 comprobaciones pilla 99 de 100» sale de 100 casos; calculado sobre todos es el 95 %.
- Q20 no falta: está dentro de Q19. La que falta es Q28.

## Lo que no se ha podido comprobar

- 13 bloques de PHI, sin su código. Detalle en [lo que falta](../PHI_RECOVERY/INFORME_DE_LO_QUE_FALTA.md).
- Ningún problema real: todo son simulaciones.
- Los tiempos se midieron con el Mac ocupado; valen las proporciones, no los milisegundos.
- La búsqueda de antecedentes no es un estudio legal.
