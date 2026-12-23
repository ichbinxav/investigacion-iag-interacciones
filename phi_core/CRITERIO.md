# PHI CORE: qué tiene que pasar para decir que funciona

Escrito el 23-12-2026 a las 10:52, antes de probar la máquina entera y sin haber abierto el examen (`universos/`). El examen lo escribió otro agente que no vio los lenguajes. Hay ya primeras versiones de los lenguajes; ninguna medida en el examen.

**Orden:** se acaba la máquina → se congela con huellas → se pasa el examen una sola vez, con semillas de 5000 en adelante, que nadie ha usado → se publica todo.

**Examen:** 12 familias, 20 universos por familia, 300 observaciones por universo. La máquina no sabe en qué familia está. Todas las máquinas ven los mismos universos y las mismas preguntas. Rivales: los de `universos/rivales.py`. El rival a batir es **el mejor de media en este mismo examen**, que es el caso peor para nosotros. Unidad: el universo, agrupado por familia; intervalos del 95 % remuestreando familias y universos.

## Pasa si cumple los cuatro
1. **Es general.** En las familias que se pueden aprender, acierta al menos **3 puntos** más que el mejor rival, con el intervalo entero por encima de cero.
2. **No es buena en una cosa y mala en el resto.** Frente a ese rival, pierde por más de 2 puntos en **2 familias como mucho**.
3. **Sabe cuándo no sabe.** En la familia de puro azar dice «no lo sé» en al menos **19 de 20**. Y cuando dice que se fía, acierta al menos el 90 % en al menos **9 de cada 10** universos.
4. **Nota los cambios.** En la familia que cambia de ley avisa en al menos **16 de 20**; en las que no cambian, da falsas alarmas en **el 5 % de los universos como mucho**.

## Se publica, pero no decide
- Acierto con 75 y 150 observaciones.
- La máquina sin cada pieza: memoria, elegir, comprobar, vigilar, reparar y cada lenguaje.
- **Memoria:** vidas de 60 universos mezclados; observaciones que gasta con lo aprendido frente a una recién nacida.
- Resultado por familia, también las que pierda, y tiempo de cálculo.

## Qué NO demostraría
Aunque pase, son mundos artificiales y pequeños escritos por otra IA. No sería una IAG, ni prueba de que se mejore a sí misma: eso lo miden las [reglas de automejora](../automejora/REGLAS.md).

Si falla alguno, no se cambia el criterio: se dice cuál falla, se arregla la máquina y se escribe **otro** examen.
