# Contrastes secundarios registrados antes de medir la calidad

Estos contrastes no cambian las cinco configuraciones primarias, el criterio del 2 % ni la selección de los controles.

## Dos bloques a coste medido

La extensión de Órbitas 11 indicó que cambiar la asignación entre los bloques 23 y 25 podía mejorar la calidad. El experimento actual retira de G todos los ascensos de precisión del bloque 23, del bloque 25, o de ambos. Se mantienen los otros 26 bloques, la entrada y la salida sin cambios. Si falta un ascenso en alguno, declarar el contraste inviable. Los números de bloque empiezan en cero. Cada alternativa comparte el estado de G tras los primeros 23 bloques. Se reconstruyen los cinco últimos y se calcula la NLL final en el vocabulario completo.

Se designan por 0 y 1 las calidades reducida y original de G en cada bloque. Si $L_{ab}$ es la NLL media, el beneficio de añadir A sin B es $L_{00}-L_{10}$. Con B es $L_{01}-L_{11}$. Su diferencia es $I=L_{11}-L_{01}-L_{10}+L_{00}$. Una contribución separable predice $I=0$. El efecto se expresa en nats y en nats por millón de bytes. Se comprobará si el orden del beneficio por byte entre los dos bloques fijado por el objetivo G se reproduce en ambos lotes. La comparación es exploratoria. Los cuatro estados no constituyen una rejilla optimizada.

## Compensación adicional de las activaciones

Se prepara una sexta prueba exploratoria. Partir siempre de G. Reservar 28 × 2 × 3.584 escalares FP16 y una cabecera de 32 bytes, retirando los ascensos de menor ganancia por byte de G hasta que quepan. Para cada bloque estimar, con las seis ventanas de calibración y el estudiante ya corregido hasta ese punto, un desplazamiento medio normalizado que lo acerque al estado BF16. Separar el primer token y los demás. Elegir la intensidad que minimiza el error cuadrático al dejar fuera una ventana por vez. Mantener el coeficiente entre 0 y 1. Guardar la corrección redondeada y usarla tanto en la calibración del siguiente bloque como en inferencia. El control de ablación tendrá exactamente las mismas matrices degradadas sin la corrección. No ajustar ningún parámetro con texto de prueba. Declarar los resultados por separado. La evaluación secundaria no acredita por sí sola el umbral primario.

## División de las proyecciones

Al auditar los índices antes de resolver el reparto se constató que, tras ordenarlos, las primeras 32 muestras pertenecían solo al primer contexto. Se alternan posiciones pares e impares en la lista de 64 índices ordenados para que ambas mitades cubran los dos contextos. Las posiciones pares sirven para la puntuación F y el ajuste del término cruzado de C. Las impares se reservan para contrastar ese término. S y P usan las 64 y la retropropagación es común. Por eso las posiciones impares no constituyen una validación independiente. La reserva de cuatro contextos aparte, con 64 posiciones medidas, solo sirve para el error cuadrático local.
