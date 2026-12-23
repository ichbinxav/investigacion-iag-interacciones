# Revision de nucleo.py (version de 9153 bytes, 23 dic 10:33)

Todo lo de abajo se ha ejecutado, siempre con lenguajes y universos de juguete: mide el bucle, no los lenguajes de verdad.
Reproducir: `python -W ignore -I -B phi_core/pruebas/revision_nucleo.py PRUEBA` (o `PRUEBA:argumento`).
Los arreglos estan como sustituciones literales en `CAMBIOS`, dentro de `revision_nucleo.py`. Se aplican en memoria: `ARREGLO=repara,bits python ...`. `nucleo.py` no se ha tocado.

## Graves

**1. Se fia de una ley falsa cuando la comprobacion tiene uno o dos episodios** (`episodios`).
Mundo `y = u + c mod 5`, con `c` oculto y distinto en cada episodio; cinco leyes, una por `c`. Ninguna vale.
| n | 40 | 60 | 80 | 120 | 300 | 900 |
|---|---|---|---|---|---|---|
| dice "fiable" (de 60) | 51 | 13 | 54 | 50 | 6 | 0 |

El acierto es 0.19-0.22, o sea azar. Causa: elige la mejor y le da el aprobado con los mismos datos, y trata los pasos de un episodio como independientes.
Arreglo `fia`: exigir 3 episodios de comprobacion y margen tambien por episodio. Queda en 0-3 de 60 hasta n=300.
**Precio:** con episodios de 12, una ley cierta no llega a fiable ni con n=100 (0/20, antes 20/20).
Con episodios de 5 (`corto`) se recupera: 17/20 en n=60 y 20/20 en n=100. Eso puede perjudicar a mundos de memoria larga; no medido.

**2. "Fiable" sin saber predecir nada** (`liston`, `mentirosa`).
- Ruido real puro, y una ley que solo describe la forma del ruido: fiable 18/30 (uniforme, n=300) y 30/30 (uniforme n=1000; dos picos n=300 y n=1000). Acierto 0. El liston es una campana de Gauss y cualquier otra forma lo salta.
- Un lenguaje que devuelve `logp = 0` siempre gana a la ley cierta 20/20, "fiable", acierto 0.20. El nucleo no comprueba que `logp` sea honrado: un error en un solo lenguaje hunde la maquina entera.

Arreglo (en `fia`): exigir tambien menos error de prediccion que la ignorante, y poner delante las que aprueban. Con todos los arreglos de entonces: `liston` 1/30, 0/30, 0/30, 0/30; con la mentirosa, acierto 1.00 y no gana nunca.

**3. La segunda reparacion parte de la ley de hace dos mundos** (`dos_cambios`, `dos_piezas`).
`_Repara` no tiene `repara`, asi que en el segundo aviso no se crea otra y sigue la primera. 39 de 39 maquinas parten de una ley caducada.
Se rompe `a` y luego `c`: acierto 0.203 (azar); con el arreglo `repara`, 0.720. Con una sola rotura no cambia nada (1.000 las dos).
Arreglo de una linea: `l = getattr(s.C[0][3], 'l', s.C[0][3])`.

**4. No ve los cambios pequenos** (`expresable`, `pequeno`).
Cambia lo que hace una entrada de cada cinco (n=900, cambio en 400) y el lenguaje sabe expresarlo:
| ruido | avisan | acierto | rival que sabe cuando cambio | con arreglo `vigila` |
|---|---|---|---|---|
| 0.05 | 9/20 | 0.900 | 1.000 | 19/20, acierto 1.000, retraso 76 |
| 0.2 | 0/20 | 0.920 | 1.000 | 12/20, acierto 0.920: **no lo resuelve** |

Sigue diciendo "fiable" 20/20. Causa: resta 1 desviacion por paso, y cada `piensa` pone la suma a cero y mezcla datos de los dos mundos.
Arreglo `vigila`: una segunda suma lenta (resta 0.3, umbral 30) que no se borra si la ley es la misma. Falsas alarmas (`alarmas`), antes y despues: ruido 0.2 n=300, 4/60 y 5/60; ruido 0.05 n=300, 0/60 y 1/60; colas t2 n=3000, 0/12 y 2/12; colas t3, 0/12 y 1/12.

**5. Una salida real constante tapa una ley perfecta** (`mixtas`).
Salida entera con ley cierta y otra real que siempre vale 7. Si la ley pone sd de 0.1, 1e-3 o 1e-5 a la constante: "no lo se" 20/20, acierto 0.61. Solo gana con 1e-6, porque la ignorante usa 1e-6 y se lleva unos +13 por paso.
Arreglo `constante`: suelo de `1e-3*max(1,|media|)` en la ignorante. Arregla 1e-3 y 1e-5; con 0.1 sigue fallando. Conviene fijar el mismo suelo en el contrato; si no, una ley con sd menor podria ganar solo por la constante (riesgo razonado, no ejecutado).

## Medios

**6. La longitud expulsa leyes ya comprobadas** (`longitud`). La ley cierta, segun los bits que declara:
| n | 200 bits | 500 bits | 1500 bits |
|---|---|---|---|
| 60 | 0.92 | 0.20 | 0.20 |
| 100 | 1.00 | 0.32 | 0.20 |
| 300 | 1.00 | 1.00 | 0.93 |

La comprobacion con datos nuevos ya castiga el exceso. Arreglo `bits`, como mucho 3 nats: 1.00 en todos los casos. Que ademas los lenguajes ordenen por bits (doble cuenta) no lo he comprobado.

**7. `examina` no controla el presupuesto** (`examen`). Una maquina con n=50 gasto 1000 observaciones sin que se notara. Por `f.step.__self__` se llega a `limpio()` y `tol`.
Arreglo `examen`: fachada que cuenta y se cierra (la tramposa se para en 50). `__self__` sigue abierto en `reset`/`step` del mundo si alguien lo busca por el cierre; para un examen serio, otro proceso.

**8. `examina` nunca llama a `acaba()`** (`examen`). Seis universos seguidos con la misma maquina: 0 llamadas a `recuerda`. Quien use solo `examina` mide "memoria" sin memoria. Con el arreglo, 6. Si el examinador externo ya llama a `acaba`, no aplicar los dos.

**9. El acierto no lleva liston** (`examen`). Un mundo sin ley que da 0 el 90% de las veces puntua 1.000 diciendo "no lo se". Hay que dar al lado el acierto de `Ignorante`.

**10. Cambio durante el examen** (`examen`). La ley se congela al empezar: cambio en 310 con n=300, acierto 0.218, 20/20 "fiable", 0 avisos. No es trampa, pero la vigilancia no se examina ahi.

**11. Revienta** (`crash`): n=0, n=1 y `largo=0` (IndexError, `C` vacia), y si una ley lanza una excepcion en `predice` (fuera de todo `try`). Arreglo `minimo` cubre n=1, `largo=0` y la ley que falla en su primera prediccion. No cubre n=0 ni una ley que falle mas tarde en `predice` o `avanza`.

## Leves

**12. Con menos de tres episodios comprueba con lo mismo que ajusto** (`cortos`). Mundo al azar y ley que memoriza: fiable 15/40 (n=14), 4/40 (n=20), 2/40 (n=26); 0/40 desde n=28. Con los arreglos, 0/40.

**13. La segunda candidata aprobaba y dice "no lo se"** (`segunda`): 1 de 40.

**14. Falsas alarmas.** Con ruido a rafagas, 12/12 maquinas dan alguna en 3000 observaciones (0.83 por mil). El arreglo 4 no lo mejora (1.00 por mil).

## Aviso sobre aplicar todo junto
Los arreglos chocan. Con `fia` la maquina pasa mas tiempo sin fiarse, y como solo vigila cuando se fia, deja de ver el segundo cambio: `dos_piezas` baja a 0.279 (con `repara` solo, 0.720).
Vigilar siempre que haya ley (`siempre`) lo sube a 0.939, pero casi nunca acaba "fiable" (1/40), y con `corto` ademas las falsas alarmas con ruido 0.2 suben a 9/60.
Recomendacion: aplicar ya 3, 6, 7, 8, 9 y 11. Aplicar 1, 2, 4 y 5 midiendo con los lenguajes de verdad.

## Lo que he intentado romper y aguanta
- Fuga entre ajuste y comprobacion (`reparto`): 0 de 1000 sin cambio y 0 de 738 con cambio.
- Cambio grande (`cambio`), en 14 momentos: avisan 36-40 de 40 si es antes de 280, retraso mediano 8-27, y ninguna alarma antes de tiempo. En 290 (10 observaciones antes del final) solo 18/40 y acierto 0.54, con 24/40 diciendo "fiable".
- Datos viejos tras el aviso (`tras_aviso`): quedan 1.2 de media en el primer episodio; no he visto que hagan dano (0/30 vuelven a la ley vieja sin reparar, 1/30 reparando con 3 observaciones extra).
- Mundo que no cambia, ruido normal o colas pesadas, n=3000: 0/12 con alarma.
- Prediccion NaN: no revienta.
- Elegir la prueba (`elegir`): no rompe nada, pero **tampoco se ve que aporte** frente a probar al azar (150 maquinas; n=30: 0.914 y 0.888; n=60: 0.995 y 0.989; n=20 y n=40 iguales). Es un juguete facil.

## Sin comprobar
Lenguajes de verdad, cambios graduales, si la memoria ayuda o estorba entre universos, el efecto de `exito` en los pesos, y que los lenguajes respeten su tiempo. `pequeno` usa un lenguaje que no puede expresar el cambio: ahi solo cuentan los avisos, no el acierto. Algunas tandas se cortaron a los 60 s: faltan ruido 0.4 con n=3000 sin arreglo y `episodios` n=900 con arreglo.
