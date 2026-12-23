# cz_a: Cognition Zero H65 a H82 frente a PHI CORE y la Inventora

23-12-2026. Bloque: aprender sin pesos, elegir experimentos, aprendizaje acumulativo y compositivo (H81), la memoria propone y otra prueba acepta (H82).

## Resultado en corto

- **No hay porte. `cz_a.py` no existe, a propósito.** Ningún mecanismo del bloque cumple a la vez las tres condiciones: funcionar frente a un rival fuerte, no estar ya dentro y tener código original aprovechable bajo el contrato.
- Lo que funciona del bloque (H82, y con condiciones H81, H77 y H80) **ya está dentro como idea reescrita**, o es una regla para **elegir la pregunta**, y eso lo decide `nucleo.py`, no un lenguaje.
- La clase de reglas de H75–H82 (su diccionario de 115 y 92 reglas) **ya la aprende PHI CORE hoy**: 99,2 % y 99,9 % de acierto en dos mundos hechos con el generador original (medido aquí, abajo).
- El código original de H81 y H82 **se ejecuta** en este Mac y da las cifras publicadas (medido aquí).
- No lancé el banco común: sin candidato no hay nada que comparar con `banco_base`. Además el banco crea una máquina nueva por universo, así que no puede ver ningún mecanismo de memoria.

## Qué he medido yo y qué cito

**Medido aquí (poco, por batería):**

| Prueba | Resultado |
|---|---|
| `challenge.py` original (H82), sus semillas | Idéntico a lo publicado: dentro 5,055 → 4,060; fuera 6,190 → 6,225; 109 falsas sin aviso de 200; aprendizaje previo 15,39 |
| `transfer_composition.py` original (H81), 10 mundos nuevos por dominio (semilla 3900000) | Binario: frío 35,0, transferencia 10,7, aprendizaje previo 18,3. Ternario: 24,1 / 8,4 / 12,2. Mismo orden que lo publicado; son solo 10 mundos |
| PHI CORE de hoy, sin candidatos, en un mundo binario de H75 (5 variables, 8 acciones, semilla 4100000), 300 observaciones | Acierto 99,2 %, «fiable», lenguaje `enteros`. Se le escapó una de las 8 reglas (`min`) |
| Igual, mundo ternario (4 variables, semilla 4100001) | Acierto 99,9 %, «fiable», lenguaje `enteros` |

Los dos mundos de PHI CORE usan `Domain` y `World` del `experiment.py` original, pero bajo el contrato: la máquina **no puede preparar el estado**, solo elige la acción y sigue el paseo. Son 2 mundos, sin ruido: valen para decir «esa clase de reglas ya está cubierta», no para una cifra.

**Citado, no repetido:** todo lo demás sale de `agentes/cz_h65_h66`, `cz_h74`, `cz_h75_h82`, `cz_refutar` y `auditoria/10` y `11`.

## Mapa

«Dentro» está juzgado leyendo `nucleo.py`, `lenguajes/enteros.py`, `planifica.py` (cabecera y `_plan`) y `automejora/maquina/motor.py`. De `automatas`, `continuo` y `programas` leí la cabecera y las funciones `recuerda`.

| Mecanismo | Qué afirma el maestro | Qué queda frente a un rival fuerte | PHI CORE | Inventora | Código original |
|---|---|---|---|---|---|
| **H65** guardar todas las ramas exploradas | 21,7 / 23,1 / 27,9 % menos composiciones que el índice de igual tamaño | Aguanta: 21–29 % frente al mejor índice fijo, 120 de 120 mundos. El valor está en guardar lo explorado, no la respuesta (auditoría 10). Pierde frente a estabilizadores con 8 y 9 elementos | No. `planifica.py` solo pule el plan anterior (`previo`) | No (no planifica) | `H65.zip`: `zero.js`. Node está instalado; la auditoría 10 lo repitió |
| **H66-A** certificado algebraico + selector por recompensa | 19–39 % menos tiempo; el selector iguala al mejor fijo | No aguanta: es la búsqueda hacia atrás de siempre; el selector queda 0,03 % peor que un brazo fijo | Parecido solo en lo que no funciona: `nucleo` da más crédito al lenguaje que más acierta (`exito`) | No | `Traspaso_Maestro.zip`: `inicios/h66/COGNITION_H66/h66.js` y `reward.js` (`H66.zip` trae la rama C++). El informe de `cz_h65_h66` repitió `reward_results.json` byte a byte |
| **H66-B** tablas por estabilizadores | 61–93 % menos tiempo final | Aguanta (17–80 % final frente a rival reforzado), pero es Schreier-Sims y no aprende; la versión que aprende empeora | No | No | `H66.zip`: `lab.cpp`. Necesita SSSE3; en este Mac, con la capa NEON de `agentes/cz_h65_h66/neon` |
| **H67** acortar rutas | Rutas más cortas con índices auxiliares | Pierde en longitud y en tiempo total en los tres tamaños | No | No | `H74.zip`: `shorten.cpp` |
| **H69/H73** elegir estrategia por umbral | Ya el maestro dice que sale peor | No aguanta | No | No | `H74.zip`: `irreversible.py` |
| **H70** poda por dominancia con acciones sin inversa | Mitad de expansiones | Correcta, pero la bidireccional clásica es 3 a 18 veces más rápida | No | No | `H74.zip`: `irreversible.py`, Python puro |
| **H71** cociente exacto de estados | 60–65 % de ahorro con 256 copias | Mal atribuido (21–23 % con su propio CSV); un solo cambio deshace el cociente; se paga tras 840–7.700 consultas | Parecido: `automatas` funde y parte estados con coste de descripción y tolera ruido | No | `H74.zip`: `quotient.py`, `fastquot*.cpp` |
| **H68/H74** memoria acumulativa de rutas y de «no hay camino» | 25–47 % en el tramo final | Mixto: la caché completa gana al final; 12,6–59 veces más caro que la BFS directa en total | No | No | `H74.zip`: `learn.cpp`, `goal.cpp` |
| **H72** transferir planes con certificado | 5.000 de 5.000 aceptadas | El certificado global reutiliza el 2,7 % si algo cambia. Reutilizar y comprobar al ejecutar llega al 80–100 % **solo si el agente sabe dónde está** | Parecido: `planifica.actua` replanifica y corrige al ejecutar | No | `H74.zip`: `transfer.py` |
| **H75 (C++)** índice con tabla hash | 61–63 % frente al modo 1 | No: la búsqueda directa gana por 4,8 a 11,5 veces | No | No | `H82.zip`: `h75.cpp`, `build75.py` |
| **H75/H76** espacio de versiones sobre un diccionario finito de reglas | Una observación fija muchas transiciones; certifica cuando queda una sola regla | Correcto con sus premisas: regla dentro del diccionario, sin ruido, se puede preparar cualquier estado | Parecido: leyes puntuadas por evidencia y comprobadas con episodios apartados. Tolera ruido; no da certificado | Parecido: mismo esquema, con evidencia | `H75_H82.zip`: `experiment.py` (`Domain`, `Agent`). Python puro, se ejecuta |
| **H77** redirigir la pregunta a otra que informe más | 5,7–6,6 % menos que el pasivo, con garantía de no gastar más | La demostración es correcta. Pierde frente a identificar a demanda | La misma idea reescrita, más floja: `_prueba` elige la entrada donde más discrepan las 5 mejores leyes, entre 12 entradas al azar. Sin la garantía | La misma idea reescrita: `_elige` va a la acción con más entropía | `experiment.py`: `refine_probe` |
| **H78** certificar solo la salida final con conjuntos de reglas posibles | Cotas de distancia y certificado de trayectoria | Correcto con sus premisas; no hay rival medido | No. Predice con la mejor ley o la mezcla; no lleva conjuntos | No | `experiment.py` |
| **H79** sorpresa, progreso, valencia | El maestro ya los presenta como contadores | No aportan: gastan más que identificar a demanda | No | No | `experiment.py`: `explore` |
| **H80** identificar la regla solo cuando se pide | 15,47 frente a 16,13 consultas | Aguanta con 40 tareas y está casi en el óptimo. Con 8 tareas o menos gana preguntar solo lo pedido (12–68 %) | No: el contrato no tiene «tareas pedidas»; el examen pregunta por todo | No | `experiment.py`: modo `lazy_symbolic` |
| **H81** componer reglas ya aprendidas | 68,58 % menos consultas; 18,12 % contando el aprendizaje | 17–18 % contando la práctica. Gana a un aprendiz sin práctica solo si este no sabe cuántas reglas comunes hay. Se le da la forma «dos reglas compuestas» | Parecido: `enteros` guarda tablas comprobadas y las prueba solas o dentro de otra ley; `programas` guarda macros. No he visto pieza compuesta con pieza en `enteros` | La misma idea reescrita: formas `gg` (pieza con pieza) y `pt` (pieza dentro de pieza) | `H75_H82.zip`: `transfer_composition.py`. Se ejecuta en 3 s |
| **H82** la memoria propone, la clase amplia acepta | 19,68 % menos dentro; +0,57 % fuera; sin errores | Aguanta: 19,48 % dentro, +3,9 % con composiciones de fuera, 0 errores; a 0,57 consultas del mínimo. La práctica previa se paga con unas 16 operaciones. Una mezcla bayesiana mitad y mitad empata | La misma idea reescrita: la memoria solo añade candidatos; compiten con todo el lenguaje y deciden los episodios apartados. Falta la regla de H82 para elegir la pregunta | Parecido: las piezas compiten con tablas en blanco por evidencia, pero no hay una segunda prueba aparte | `H75_H82.zip`: `challenge.py`. Se ejecuta en 16 s y repite lo publicado |
| **Rama h82** sondeo por coordenadas y políticas guardadas | 171 y 204 llamadas en vez de 3.087 y 7.500 | Con sus premisas bastan 63 y 60, pero ese atajo pierde toda protección. Una fórmula sin memoria iguala a las políticas guardadas | No: no se puede preparar el estado | No | `H82.zip`: `experiment.py`, `macros.py`, `stress.py` |

## Por qué no hay porte

**1. Lo que funciona ya está dentro.**
- H82 es el bucle de `nucleo.py`: `ajusta` recibe la memoria y propone, `piensa` puntúa esas propuestas junto a todo lo demás y decide con episodios que ninguna ley vio. Si nada pasa, dice «no lo sé».
- H81 está en la Inventora (`gg`, `pt`) y, en parte, en `enteros` y `programas`.
- La clase de reglas de H75 la aprende `enteros` (medido arriba).

**2. Lo que no está dentro no es un lenguaje.**
- De H82 falta una cosa: cuando la memoria deja una sola propuesta, preguntar donde esa propuesta, si es cierta, descarta más rivales. De H77 falta la garantía. Las dos son reglas para **elegir la pregunta**.
- El contrato deja esa decisión a `nucleo._prueba`. Un lenguaje solo propone leyes. No podía editar `nucleo.py`.
- H65, H66-B, H70 y H74 son **planificación con el mundo ya conocido**. Su sitio sería `planifica.py`, no `candidatos/`.

**3. El código original pide cosas que el contrato no da.**
- **Preparar cualquier estado.** `Family.identify` pregunta `t[x]` para el estado `x` que quiera. En el contrato solo hay `reset()` y `step(u)`.
- **Sin ruido.** Usa intersección exacta de máscaras (`assert b`). El banco tiene un 5 % de ruido: la regla verdadera quedaría eliminada a la primera lectura mala.
- **Clase finita dada por entero.** Enumera todas las tablas (hasta 13.225 y 8.464 composiciones antes de quitar repetidas). Y se le dice que la acción nueva es «dos reglas compuestas».
- Quitando esas tres cosas no queda código original: quedaría una reescritura, que es justo lo que ya hay.

**4. El banco no lo vería.** `junta_prueba.py` crea un `PhiCore` nuevo por universo. La memoria llega vacía, así que H81 y H82 no pueden cambiar ningún número del banco.

## Qué habría que cambiar para cubrirlo

Por orden de lo que más creo que aportaría. **Nada de esto está medido.**

1. **Dejar que la pregunta use la regla de H82.** En `nucleo._prueba`: si la ley que va primera viene de la memoria, puntuar cada entrada por cuánto peso de las rivales quedaría descartado si esa ley acierta. Hoy mira solo 12 entradas al azar y 5 leyes. Se puede copiar casi literal de `challenge.py`, función `query`, rama `elif c:`.
2. **Un banco con vidas.** Varios universos seguidos con la misma máquina y piezas compartidas, comparando con memoria y sin ella y **contando el aprendizaje previo**. Sin esto no se puede medir H81 ni H82. El rival obligado es el «conjunto» de `agentes/cz_h75_h82/rivales_h81_h82.py`.
3. **Pieza compuesta con pieza en `enteros`**, como `gg` y `pt` de la Inventora. Es la parte de H81 que no he visto en PHI CORE.
4. **Universos con `pon(estado)`** opcional. Sin poder preparar el estado, H77, H80 y el sondeo de la rama h82 no se aplican.
5. **Tareas pedidas.** H80 necesita saber qué se va a usar. Hoy el examen pregunta paseos al azar.
6. **En `planifica.py`:** guardar todo lo recorrido entre metas del mismo universo (H65) y tener la búsqueda bidireccional como rival. Ya lo pedía la auditoría 10.

## Límites de esta revisión

- Dos mundos, sin ruido y sin memoria, para la prueba de PHI CORE. La máquina iba con carga cercana a 29; los tiempos (105–125 s de reloj por mundo) no valen.
- No medí nada con vidas, que es donde H81 y H82 deberían notarse.
- No abrí `universos/`, `agente_conjunto/examen` ni `agente_conjunto/resultados`.
- No ejecuté H65, H66 ni H74; su estado «se puede ejecutar» sale de los informes de `agentes/` y de la auditoría 10.
- De `motor.py` leí la cabecera, `explora`, `_elige`, `cierra` y `fin_mundo`, no las 460 líneas.

## Cómo repetir lo medido

Los programas de prueba están en una carpeta temporal que puede borrarse: `/private/tmp/claude-501/s/366774785156/scratchpad/cz_a/` (`mio/` los míos, `orig/` tres archivos sacados del ZIP, `sal/` las salidas).

- Originales: sacar `experiment.py`, `transfer_composition.py` y `challenge.py` de `COGNITION_ZERO_H75_H82.zip` a una carpeta y ejecutarlos con esa carpeta en la ruta de Python. `challenge.py` escribe `challenge_final.json` en la carpeta actual.
- Mundo de H75 bajo el contrato (lo esencial de `mio/mundo_h75.py`):

```python
import experiment as ex, nucleo, random
class U:
    tol = 0
    def __init__(s, q, n, k):
        s.d = ex.Domain(q, n); s.w = ex.World(s.d, k); s.r = random.Random(k * 7 + 1); s.x = 0
        s.forma = dict(entrada=[(0, s.d.A - 1, True)], salida=['entero'] * n)
    def _sal(s, x): return tuple(s.d.digits[x])
    def reset(s): s.x = s.r.randrange(s.d.S); return s._sal(s.x)
    def limpio(s, u): return s._sal(s.w.f[u[0]][s.x])
    def step(s, u): s.x = s.w.f[u[0]][s.x]; return s._sal(s.x)
L = [l for x in nucleo.carga('lenguajes', 'LENGUAJES') for l in x]
print(nucleo.examina(U(2, 5, 4100000), nucleo.PhiCore(L, semilla=4100000), n=300))
```
