# Auditoría 02: diseño de la prueba de automejora

## Veredicto

El diseño es serio y aguanta: las 9 huellas cuadran, `tamano.py` reproduce su salida línea a línea y su 90 % en el paso 1 me sale 91 % con el control incluido. No he encontrado ninguna trampa que regale la victoria entera. Sí hay cuatro reglas flojas y una potencia calculada con una dispersión menor que la que ya se ve en la práctica. Nada congelado se ha tocado; abajo van enmiendas para decidir **antes** de congelar los mundos.

## Fallos

**Medios**

1. **La dispersión supuesta se queda corta.** `tamano.py` usa 0,55 por mundo como media y 0,70 como alta. En `maquina/practica/v3`, Inventora frente a Nueva da 0,77 (cerca) y 0,90 (cadena); frente a la Memoria, 0,62 y 0,88. Con 0,85 y un ahorro real del 25 %, el paso 1 baja de 91 a 73 % y los tres pasos seguidos de 85 a 56 %. REGLAS no da la cifra de los tres seguidos. Con un ahorro del 40 % o más no importa (99 %). En la práctica se ve cerca del 60 %, pero con 2 vidas y mundos escritos por quien hace la máquina.
2. **El control sin biblioteca supone que allí el ahorro es cero.** La Inventora también cambia cómo busca, así que puede ahorrar algo sin biblioteca. Si ahorra un 10 % sin ella y un 25 % con ella, el paso 1 pasa el 55 % de las veces, no el 91 %. Una máquina buena puede suspender por esto.
3. **«Positivo en los 4 tipos» no demuestra nada tipo a tipo.** Si en uno de los cuatro no transfiere nada, se pasa igualmente un 25 % de las veces.
4. **La regla de falsas alarmas tiene una puerta abierta.** «Como mucho 6, o no más que la Nueva»: si las dos dan un 10 % de falsas alarmas, se pasa el 52 % de las veces.
5. **El 960 de «no llega» decide el tamaño del ahorro cuando la Nueva se satura.** En «cadena» de práctica la Nueva no llega en 22 de 23 mundos. El mismo ahorro sale 59, 76 u 86 % según se ponga 480, 960 o 1.920. El signo no cambia; la cifra sí.
6. **El coste total depende del reloj.** En las vidas de práctica v4 la Inventora gasta unos 4,5 s por mundo, que son unas 225 observaciones, casi tanto como lo que observa (unas 280). El mismo trabajo repetido 25 veces dio hasta 1,85 veces más segundos de CPU en este Mac cargado. Afecta a «sale a cuenta» y al paso 3.

**Leves**

7. Una máquina parada en el 94 % marca el 95 % por suerte en el 33 % de los casos con tres miradas (55 % con seis). Afecta a todas por igual.
8. Si una misma vida presta su Inventora a muchas («otra biblioteca»), las vidas dejan de ser independientes: con una para todas, el falso «gana» sube del 2,5 al 28 %. Usando cada una una sola vez no pasa. El código de práctica busca en rueda, que es lo correcto, pero REGLAS no lo exige.
9. El ensayo no se parece a la prueba: corta desde 30 y no desde 15, usa 5 mundos por vida y no mete la operación dentro de otra ley. Allí la Nueva costaba 133 observaciones y llegaba siempre; en los mundos «cerca» de práctica falla en 9 de 24.
10. `techo.py` mide **una** ley con estados al azar, no un mundo entero. Sus 92–98 % no son el techo de un mundo.
11. No he encontrado los datos crudos del ensayo ni del techo, solo los resúmenes: esas dos salidas no se pueden recalcular desde lo guardado.
12. En `maquina/` no aparece todavía nada que mida alarmas ni la repetición de mundos antiguos, y las dos son condición para todo.

## Bien

- **Hay sitio:** la Referencia ahorra 74 % en cerca, 86 % en cadena, 79 % en índice y 74 % en decide (24 mundos, 2 vidas cada uno), muy por encima del 40 % pedido.
- La condición de no olvidar está bien dimensionada: de 4 a 7 puntos de desviación por mundo dan un error de 0,3 a 0,45 puntos con 24 vidas.
- Las 50 horas previstas parecen holgadas: a 3–5 s de CPU por mundo me salen unas 25 (cuenta mía, unos 21.600 mundos).
- `techo.py` promedia solo las 200 mejores hipótesis; en los 16 casos reducidos que probé no cambia nada.

## Enmiendas propuestas (medidas por simulación, sin aplicar)

| Cambio | Antes | Después |
|---|---|---|
| 24 vidas sin biblioteca en vez de 12 (un 19 % más de mundos) | pasa 55 % (ahorro 25 % con, 10 % sin); 72 % con la dispersión de práctica y 0 % sin | 74 %; 89 % |
| Falsas alarmas: hasta 6, o no más que la Nueva **y nunca más de 12** | pasa 52 % con tasas del 5 y del 10 % | 0 %. Con tasa del 1 %, igual: 70 % |
| Decir «le sirve en los 4 tipos» solo si cada tipo tiene su límite inferior (95 %, un lado) sobre cero | 25 % de falsos con un tipo nulo | 0 %. Precio: con ahorro real del 25 % casi nunca se podrá decir (15 %); con el 40 %, 97 % |
| Al marcar 95 %, repetir con otras 600 predicciones y usar la media | 33 % de marcas falsas parada en 94 % | 9 %. Quien está en 95,5 % pasa de 99 a 98 % |
| Cada Inventora se presta a una sola vida | falso «gana» 28 % en el peor reparto | 0,1 % |

La tercera no debe sustituir al criterio actual, solo limitar la frase. Sin medir, pero recomendadas: publicar el ahorro también con 480; exigir que la Nueva aprenda al menos la mitad de los mundos de cada tipo; cobrar operaciones contadas en vez de segundos; publicar cuántas veces se cambiaron los mundos hasta cumplir el 40 %.

## Para la IAG (PHI CORE)

Ayuda el método: rival con memoria, control sin nada que reutilizar y universo secreto. Conviene copiarlo en `phi_core/`. No ayuda leer un aprobado como avance hacia una IAG: son mundos de 5 variables, y REGLAS ya lo dice.

## Qué falta

- No he repetido el ensayo con el agente real ni `techo.py` completo (no cabía en 40 s con la máquina cargada). La rareza de que la fórmula de 2 operaciones cueste más sin ruido (19,2) que con ruido (14,6) queda sin explicar.
- No he auditado `motor.py`, no he abierto `phi_core/` y de `revisiones.json` solo he leído un recorte.
- Los datos de práctica v3 son de una versión anterior del motor, con fallos ya conocidos; v4 seguía corriendo cuando la leí.
- Mis simulaciones usan el mismo modelo normal que `tamano.py`.

Para repetirlo: `potencia2.py` → `salida_potencia2.txt`; `mide_practica.py` → `salida_mide_practica.txt`; `ret.py`, `techo_ligero.py`, `techo_medio.py` y `reloj.py` (sus salidas solo están citadas aquí).
